import React, { useState, useEffect } from 'react';

function App() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [message, setMessage] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [documents, setDocuments] = useState([]);
  const [selectedDocument, setSelectedDocument] = useState(null);
  const [isDetailModalOpen, setIsDetailModalOpen] = useState(false);

  // 加载文档列表
  const loadDocuments = async () => {
    try {
      const response = await fetch('/api/documents');
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      const data = await response.json();
      if (data.documents) {
        setDocuments(data.documents);
      } else {
        setDocuments([]);
      }
    } catch (error) {
      console.error('加载文档列表失败:', error);
      // 静默失败，不显示错误消息，因为这是后台操作
    }
  };

  // 组件挂载时加载文档列表
  useEffect(() => {
    loadDocuments();
  }, []);

  // 确保searchResults中的文档ID也能被正确处理
  // 当从搜索结果中查看文档时，将文档添加到documents数组中
  useEffect(() => {
    if (searchResults.length > 0) {
      // 提取搜索结果中的文档ID和基本信息
      const searchResultDocs = searchResults.map(result => ({
        id: result.document_id,
        filename: result.filename,
        created_at: result.created_at,
        content: result.content,
        file_type: result.filename.split('.').pop().toLowerCase(),
        file_size: 0,
        source: 'search_result'
      }));
      
      // 将搜索结果中的文档合并到documents数组中，避免重复
      setDocuments(prevDocs => {
        const existingIds = new Set(prevDocs.map(doc => doc.id));
        const newDocs = searchResultDocs.filter(doc => !existingIds.has(doc.id));
        return [...prevDocs, ...newDocs];
      });
    }
  }, [searchResults]);

  // 处理文件选择
  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      setSelectedFile(file);
      setMessage(null); // 清除之前的消息
    }
  };

  // 处理文件上传
  const handleUpload = async (e) => {
    e.preventDefault();
    
    if (!selectedFile) {
      setMessage({ type: 'error', text: '请选择要上传的文件' });
      return;
    }

    // 验证文件类型
    const allowedExtensions = ['txt', 'json'];
    const fileExtension = selectedFile.name.split('.').pop().toLowerCase();
    if (!allowedExtensions.includes(fileExtension)) {
      setMessage({ type: 'error', text: '仅支持 TXT 和 JSON 格式的文件' });
      return;
    }

    // 验证文件大小（10MB）
    const maxSize = 10 * 1024 * 1024;
    if (selectedFile.size > maxSize) {
      setMessage({ type: 'error', text: `文件大小超过限制，最大支持 ${maxSize / (1024 * 1024)}MB` });
      return;
    }

    setIsLoading(true);
    setMessage(null);

    try {
      const formData = new FormData();
      formData.append('file', selectedFile);

      const response = await fetch('/api/upload', {
        method: 'POST',
        body: formData
      });

      let result;
      try {
        const contentType = response.headers.get('content-type');
        if (contentType && contentType.includes('application/json')) {
          result = await response.json();
        } else {
          const text = await response.text();
          throw new Error(`服务器返回非JSON格式: ${text.substring(0, 100)}`);
        }
      } catch (jsonError) {
        console.error('解析响应失败:', jsonError);
        if (!response.ok) {
          throw new Error(`服务器错误 (${response.status}): ${response.statusText}`);
        }
        throw new Error('服务器响应格式错误');
      }
      
      if (response.ok) {
        setMessage({ type: 'success', text: '文件上传成功' });
        setSelectedFile(null);
        // 重置文件输入框
        const fileInput = document.getElementById('fileInput');
        if (fileInput) {
          fileInput.value = '';
        }
        loadDocuments(); // 重新加载文档列表
      } else {
        // 处理错误响应
        const errorMessage = result?.detail || result?.message || result?.error || `文件上传失败 (${response.status})`;
        setMessage({ type: 'error', text: errorMessage });
      }
    } catch (error) {
      console.error('上传失败:', error);
      const errorMessage = error.message || '文件上传失败，请检查网络连接或后端服务是否正常运行';
      setMessage({ type: 'error', text: errorMessage });
    } finally {
      setIsLoading(false);
    }
  };

  // 处理搜索
  const handleSearch = async (e) => {
    e.preventDefault();
    
    if (!searchQuery.trim()) {
      setMessage({ type: 'error', text: '搜索查询不能为空' });
      return;
    }

    setIsLoading(true);
    setMessage(null);
    setSearchResults([]);

    try {
      const response = await fetch(`/api/search?query=${encodeURIComponent(searchQuery)}`);
      let result;
      try {
        const contentType = response.headers.get('content-type');
        if (contentType && contentType.includes('application/json')) {
          result = await response.json();
        } else {
          const text = await response.text();
          throw new Error(`服务器返回非JSON格式: ${text.substring(0, 100)}`);
        }
      } catch (jsonError) {
        console.error('解析响应失败:', jsonError);
        if (!response.ok) {
          throw new Error(`服务器错误 (${response.status}): ${response.statusText}`);
        }
        throw new Error('服务器响应格式错误');
      }
      
      if (response.ok) {
        setSearchResults(result.results);
        if (result.results.length === 0) {
          setMessage({ type: 'success', text: '未找到匹配的文档' });
        }
      } else {
        setMessage({ type: 'error', text: result.detail || '搜索失败' });
      }
    } catch (error) {
      console.error('搜索失败:', error);
      setMessage({ type: 'error', text: '搜索失败，请重试' });
    } finally {
      setIsLoading(false);
    }
  };

  // 处理文档删除
  const handleDeleteDocument = async (documentId) => {
    if (!window.confirm('确定要删除该文档吗？')) {
      return;
    }

    try {
      const response = await fetch(`/api/documents/${documentId}`, {
        method: 'DELETE'
      });
      
      if (response.ok) {
        loadDocuments(); // 重新加载文档列表
        setMessage({ type: 'success', text: '文档删除成功' });
      } else {
        let errorMessage = '文档删除失败';
        try {
          const result = await response.json();
          errorMessage = result.detail || errorMessage;
        } catch (e) {
          // 如果响应不是JSON，使用默认错误消息
        }
        setMessage({ type: 'error', text: errorMessage });
      }
    } catch (error) {
      console.error('删除文档失败:', error);
      setMessage({ type: 'error', text: '文档删除失败，请重试' });
    }
  };

  // 查看文档详情
  const handleViewDocument = async (documentId) => {
    try {
      console.log('开始查看文档详情，文档ID:', documentId);
      setIsLoading(true);
      // 直接从documents数组中查找文档，避免API调用
      const doc = documents.find(d => d.id === documentId);
      if (doc) {
        console.log('找到文档:', doc);
        setSelectedDocument(doc);
        setIsDetailModalOpen(true);
      } else {
        // 如果在本地找不到，再尝试API调用
        console.log('本地未找到文档，尝试API调用');
        const response = await fetch(`/api/document/${documentId}`);
        console.log('API响应状态:', response.status);
        const responseText = await response.text();
        console.log('API响应内容:', responseText);
        const data = JSON.parse(responseText);
        console.log('解析后的API响应:', data);
        if (data.document) {
          console.log('API返回文档:', data.document);
          setSelectedDocument(data.document);
          setIsDetailModalOpen(true);
        } else {
          setMessage({ type: 'error', text: '文档不存在或已被删除' });
        }
      }
    } catch (error) {
      console.error('查看文档详情失败:', error);
      setMessage({ type: 'error', text: '查看文档详情失败，请重试' });
    } finally {
      setIsLoading(false);
    }
  };

  // 关闭详情模态框
  const closeDetailModal = () => {
    setIsDetailModalOpen(false);
    setSelectedDocument(null);
  };

  return (
    <div className="container">
      <header>
        <h1>健康文档语义检索系统</h1>
        <p>上传健康文档，支持自然语言语义检索</p>
      </header>

      {/* 上传文档部分 */}
      <section className="upload-section">
        <h2 className="section-title">上传健康文档</h2>
        
        {message && (
          <div className={`message ${message.type}`}>
            {message.text}
          </div>
        )}
        
        <form className="upload-form" onSubmit={handleUpload}>
          <div className="file-input" onClick={() => document.getElementById('fileInput').click()}>
            <input
              id="fileInput"
              type="file"
              onChange={handleFileChange}
              accept=".txt,.json"
            />
            <label className="file-input-label">
              {selectedFile ? selectedFile.name : '点击或拖拽文件到此处上传 (TXT, JSON)'}
            </label>
          </div>
          
          <button
            type="submit"
            className="upload-btn"
            disabled={isLoading || !selectedFile}
          >
            {isLoading ? '上传中...' : '上传文件'}
          </button>
        </form>
      </section>

      {/* 已上传文档部分 */}
      {documents.length > 0 && (
        <section className="documents-section">
          <h2 className="section-title">已上传文档</h2>
          <div className="documents-list">
            {documents.map(doc => (
              <div key={doc.id} className="document-item">
                <div className="document-info">
                  <div className="document-name" onClick={() => handleViewDocument(doc.id)} style={{ cursor: 'pointer', textDecoration: 'underline' }}>{doc.filename}</div>
                  <div className="document-date">
                    {new Date(doc.created_at).toLocaleString()}
                  </div>
                </div>
                <div className="document-actions">
                  <button
                    className="view-btn"
                    onClick={() => handleViewDocument(doc.id)}
                  >
                    查看
                  </button>
                  <button
                    className="delete-btn"
                    onClick={() => handleDeleteDocument(doc.id)}
                  >
                    删除
                  </button>
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* 搜索部分 */}
      <section className="search-section">
        <h2 className="section-title">语义检索</h2>
        <form className="search-form" onSubmit={handleSearch}>
          <input
            type="text"
            className="search-input"
            placeholder="输入搜索关键词，例如：高血压 体检报告"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            disabled={isLoading}
          />
          <button
            type="submit"
            className="search-btn"
            disabled={isLoading || !searchQuery.trim()}
          >
            {isLoading ? '搜索中...' : '搜索'}
          </button>
        </form>
      </section>

      {/* 搜索结果部分 */}
      {searchResults.length > 0 && (
        <section className="results-section">
          <h2 className="section-title">搜索结果</h2>
          <div className="results-list">
            {searchResults.map((result, index) => (
              <div key={index} className="result-item">
                <div className="result-header">
                  <div className="result-filename" onClick={() => handleViewDocument(result.document_id)} style={{ cursor: 'pointer', textDecoration: 'underline' }}>{result.filename}</div>
                  <div className="result-similarity">
                    相似度: {(result.similarity * 100).toFixed(2)}%
                  </div>
                </div>
                <div className="result-content">{result.content}</div>
                <div className="result-footer">
                  <div className="result-date">
                    {new Date(result.created_at).toLocaleString()}
                  </div>
                  <button
                    className="view-btn"
                    onClick={() => handleViewDocument(result.document_id)}
                  >
                    查看详情
                  </button>
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* 文档详情模态框 */}
      {isDetailModalOpen && selectedDocument && (
        <div className="modal-overlay" onClick={closeDetailModal}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h3>文档详情</h3>
              <button className="close-btn" onClick={closeDetailModal}>&times;</button>
            </div>
            <div className="modal-body">
              <div className="detail-item">
                <div className="detail-label">文件名:</div>
                <div className="detail-value">{selectedDocument.filename}</div>
              </div>
              <div className="detail-item">
                <div className="detail-label">文档ID:</div>
                <div className="detail-value">{selectedDocument.id}</div>
              </div>
              <div className="detail-item">
                <div className="detail-label">创建时间:</div>
                <div className="detail-value">{new Date(selectedDocument.created_at).toLocaleString()}</div>
              </div>
              {selectedDocument.file_type && (
                <div className="detail-item">
                  <div className="detail-label">文件类型:</div>
                  <div className="detail-value">{selectedDocument.file_type}</div>
                </div>
              )}
              {selectedDocument.file_size !== undefined && (
                <div className="detail-item">
                  <div className="detail-label">文件大小:</div>
                  <div className="detail-value">{Math.round(selectedDocument.file_size / 1024)} KB</div>
                </div>
              )}
              {selectedDocument.source && (
                <div className="detail-item">
                  <div className="detail-label">来源:</div>
                  <div className="detail-value">{selectedDocument.source}</div>
                </div>
              )}
              <div className="detail-item">
                <div className="detail-label">内容:</div>
                <div className="detail-content">
                  {selectedDocument.content}
                </div>
              </div>
            </div>
            <div className="modal-footer">
              <button className="close-btn" onClick={closeDetailModal}>关闭</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
