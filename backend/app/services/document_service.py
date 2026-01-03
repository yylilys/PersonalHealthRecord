import json
import uuid
import os
import traceback
from datetime import datetime
from app.services.interfaces import DocumentServiceInterface, VectorServiceInterface
from app.config import settings
from typing import List, Dict, Any, Optional

class DocumentService(DocumentServiceInterface):
    def __init__(self, vector_service: VectorServiceInterface):
        self.vector_service = vector_service
        self.documents = {}
        # 创建临时存储目录
        try:
            os.makedirs(settings.VECTOR_STORE_PATH, exist_ok=True)
            print(f"[INFO] Created vector store directory: {settings.VECTOR_STORE_PATH}")
        except Exception as e:
            print(f"[ERROR] Failed to create vector store directory: {str(e)}")
        
        # 加载已保存的文档
        try:
            self._load_documents_from_files()
            print(f"[INFO] Loaded {len(self.documents)} documents from files")
        except Exception as e:
            print(f"[ERROR] Failed to load documents from files: {str(e)}")
            traceback.print_exc()
    
    def process_document(self, filename: str, content: bytes, oss_path: str) -> str:
        """
        处理文档并向量化
        
        Args:
            filename: 文件名
            content: 文件内容
            oss_path: OSS文件路径
            
        Returns:
            文档ID
        """
        try:
            # 解析文件内容
            text_content = self._parse_content(filename, content)
            print(f"[INFO] Parsed content length: {len(text_content)} characters")
            
            # 生成文档ID
            document_id = str(uuid.uuid4())
            print(f"[INFO] Generated document ID: {document_id}")
            
            # 向量化文档内容
            vector = self.vector_service.vectorize(text_content)
            print(f"[INFO] Generated vector with length: {len(vector)}")
            
            # 获取文件类型
            file_extension = filename.split(".")[-1].lower()
            
            # 保存文档元数据
            document = {
                "id": document_id,
                "filename": filename,
                "oss_path": oss_path,
                "content": text_content,
                "vector": vector,
                "created_at": datetime.now().isoformat(),
                # 扩展元数据
                "file_type": file_extension,  # 文件类型（txt/json）
                "file_size": len(content),    # 文件大小（字节）
                "source": "oss" if oss_path and oss_path != "local" else "local",  # 来源
                "last_modified": datetime.now().isoformat()  # 最后修改时间
            }
            
            # 保存到内存（临时方案）
            self.documents[document_id] = document
            print(f"[INFO] Saved document to memory: {document_id}")
            
            # 保存到本地文件（临时方案）
            self._save_document_to_file(document)
            print(f"[INFO] Saved document to file: {document_id}")
            
            return document_id
        except Exception as e:
            print(f"[ERROR] Error processing document: {str(e)}")
            traceback.print_exc()
            # 即使出错也返回一个文档ID
            document_id = str(uuid.uuid4())
            # 保存到内存，使用简化的文档数据
            self.documents[document_id] = {
                "id": document_id,
                "filename": filename,
                "oss_path": oss_path,
                "content": "Error processing document",
                "vector": [0.0] * 1536,  # 生成固定长度的零向量
                "created_at": datetime.now().isoformat()
            }
            return document_id
    
    def _parse_content(self, filename: str, content: bytes) -> str:
        """
        解析文件内容
        
        Args:
            filename: 文件名
            content: 文件内容
            
        Returns:
            解析后的文本内容
        """
        file_extension = filename.split(".")[-1].lower()
        
        try:
            # 解码内容，尝试多种编码
            text = None
            encodings = ["utf-8", "gbk", "latin-1"]
            
            for encoding in encodings:
                try:
                    text = content.decode(encoding)
                    print(f"[INFO] Successfully decoded with {encoding}")
                    break
                except UnicodeDecodeError as e:
                    print(f"[WARNING] Failed to decode with {encoding}: {e}")
                    continue
            
            if text is None:
                text = str(content)
                print(f"[WARNING] Failed all encodings, using string representation")
            
            if file_extension == "json":
                try:
                    # 解析JSON文件
                    data = json.loads(text)
                    # 将JSON转换为文本格式
                    return json.dumps(data, ensure_ascii=False, indent=2)
                except json.JSONDecodeError as e:
                    print(f"[WARNING] Failed to parse JSON, returning raw text: {e}")
                    return text[:1000]  # 限制长度，避免过大的内容
            elif file_extension == "txt":
                # 直接返回文本内容，限制长度
                return text[:1000] if len(text) > 1000 else text
            else:
                # 其他格式，返回文本内容
                return text[:1000] if len(text) > 1000 else text
        except Exception as e:
            print(f"[ERROR] Error parsing content: {str(e)}")
            traceback.print_exc()
            # 返回简化的文本
            return f"Filename: {filename}, Content size: {len(content)} bytes"
    
    def _save_document_to_file(self, document: dict):
        """
        保存文档到本地文件（临时方案）
        
        Args:
            document: 文档元数据
        """
        try:
            file_path = os.path.join(settings.VECTOR_STORE_PATH, f"{document['id']}.json")
            
            # 准备要保存的数据，简化向量以避免JSON序列化问题
            doc_to_save = document.copy()
            
            # 简化向量，只保存前20个元素，或使用字符串表示
            if 'vector' in doc_to_save and isinstance(doc_to_save['vector'], list):
                doc_to_save['vector'] = doc_to_save['vector'][:20]  # 只保存前20个元素
            
            # 限制内容长度，避免过大的文件
            if 'content' in doc_to_save and len(doc_to_save['content']) > 500:
                doc_to_save['content'] = doc_to_save['content'][:500] + "..."  # 截断过长内容
            
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(doc_to_save, f, ensure_ascii=False, indent=2)
            print(f"[INFO] Saved document to file: {file_path}")
        except Exception as e:
            print(f"[ERROR] Error saving document to file: {str(e)}")
            traceback.print_exc()
    
    def _load_documents_from_files(self):
        """
        从本地文件加载已保存的文档
        """
        if not os.path.exists(settings.VECTOR_STORE_PATH):
            print(f"[INFO] Vector store directory does not exist")
            return
        
        try:
            for filename in os.listdir(settings.VECTOR_STORE_PATH):
                if filename.endswith('.json') and filename != 'documents.json':
                    file_path = os.path.join(settings.VECTOR_STORE_PATH, filename)
                    try:
                        with open(file_path, "r", encoding="utf-8") as f:
                            document = json.load(f)
                            # 只加载有效的文档（包含必要字段）
                            if 'id' in document and 'filename' in document:
                                # 如果向量字段缺失或格式不正确，生成默认向量
                                if 'vector' not in document or not isinstance(document['vector'], list):
                                    document['vector'] = [0.0] * 1536
                                self.documents[document['id']] = document
                                print(f"[INFO] Loaded document: {document['id']} - {document['filename']}")
                    except json.JSONDecodeError as e:
                        print(f"[WARNING] Failed to parse JSON from {filename}: {e}")
                    except Exception as e:
                        print(f"[WARNING] Failed to load document from {filename}: {e}")
        except Exception as e:
            print(f"[ERROR] Error loading documents from files: {str(e)}")
            traceback.print_exc()
    
    def get_all_documents(self) -> List[Dict[str, Any]]:
        """
        获取所有文档
        
        Returns:
            文档列表
        """
        try:
            docs = list(self.documents.values())
            print(f"[INFO] Returning {len(docs)} documents")
            return docs
        except Exception as e:
            print(f"[ERROR] Error getting documents: {str(e)}")
            traceback.print_exc()
            return []
    
    def get_document(self, document_id: str) -> Optional[Dict[str, Any]]:
        """
        获取单个文档详情
        
        Args:
            document_id: 文档ID
            
        Returns:
            文档详情，如果找不到返回None
        """
        try:
            # 从内存中获取文档
            if document_id in self.documents:
                print(f"[INFO] Found document in memory: {document_id}")
                return self.documents[document_id]
            else:
                print(f"[WARNING] Document not found in memory: {document_id}")
                # 尝试从文件加载
                file_path = os.path.join(settings.VECTOR_STORE_PATH, f"{document_id}.json")
                if os.path.exists(file_path):
                    print(f"[INFO] Loading document from file: {file_path}")
                    with open(file_path, "r", encoding="utf-8") as f:
                        document = json.load(f)
                        # 确保向量字段完整
                        if 'vector' not in document or not isinstance(document['vector'], list):
                            document['vector'] = [0.0] * 1536
                        # 将文档添加到内存中
                        self.documents[document_id] = document
                        return document
                else:
                    print(f"[WARNING] Document file not found: {file_path}")
                    return None
        except Exception as e:
            print(f"[ERROR] Error getting document: {str(e)}")
            traceback.print_exc()
            return None
    
    def delete_document(self, document_id: str):
        """
        删除文档
        
        Args:
            document_id: 文档ID
        """
        try:
            # 从内存中删除
            if document_id in self.documents:
                del self.documents[document_id]
                print(f"[INFO] Deleted document from memory: {document_id}")
            
            # 从本地文件删除
            file_path = os.path.join(settings.VECTOR_STORE_PATH, f"{document_id}.json")
            if os.path.exists(file_path):
                os.remove(file_path)
                print(f"[INFO] Deleted document file: {file_path}")
            else:
                print(f"[WARNING] Document file not found: {file_path}")
        except Exception as e:
            print(f"[ERROR] Error deleting document: {str(e)}")
            traceback.print_exc()
