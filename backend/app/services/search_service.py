from app.services.interfaces import SearchServiceInterface, DocumentServiceInterface, VectorServiceInterface
from typing import List, Dict, Any, Optional

class SearchService(SearchServiceInterface):
    def __init__(self, document_service: DocumentServiceInterface, vector_service: VectorServiceInterface):
        self.vector_service = vector_service
        self.document_service = document_service
    
    def search(self, query: str, top_k: int = 5, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        语义检索文档，支持Metadata过滤
        
        Args:
            query: 搜索查询
            top_k: 返回结果数量
            filters: 过滤条件，如 {"file_type": "txt", "source": "local"}
            
        Returns:
            搜索结果列表
        """
        # 获取所有文档
        documents = self.document_service.get_all_documents()
        
        if not documents:
            return []
        
        # 1. Metadata过滤
        filtered_docs = []
        for doc in documents:
            match = True
            
            # 检查所有过滤条件
            if filters:
                # 按文件类型过滤
                if "file_type" in filters:
                    if doc.get("file_type") != filters["file_type"]:
                        match = False
                
                # 按来源过滤
                if "source" in filters:
                    if doc.get("source") != filters["source"]:
                        match = False
                
                # 按文件名包含关键词过滤
                if "filename_contains" in filters:
                    if filters["filename_contains"].lower() not in doc["filename"].lower():
                        match = False
                
                # 按最小文件大小过滤
                if "min_size" in filters:
                    if doc.get("file_size", 0) < filters["min_size"]:
                        match = False
                
                # 按最大文件大小过滤
                if "max_size" in filters:
                    if doc.get("file_size", 0) > filters["max_size"]:
                        match = False
            
            if match:
                filtered_docs.append(doc)
        
        if not filtered_docs:
            return []
        
        # 2. 文本匹配过滤，减少计算量
        matched_docs = []
        for doc in filtered_docs:
            if query.lower() in doc["content"].lower():
                # 文本匹配直接返回，不计算向量
                matched_docs.append({
                    "document_id": doc["id"],
                    "filename": doc["filename"],
                    "content": doc["content"][:200] + "..." if len(doc["content"]) > 200 else doc["content"],
                    "similarity": 0.9,  # 文本匹配直接给高相似度
                    "created_at": doc["created_at"],
                    "file_type": doc.get("file_type", "unknown"),
                    "source": doc.get("source", "unknown"),
                    "file_size": doc.get("file_size", 0)
                })
        
        # 如果有文本匹配的文档，直接返回
        if matched_docs:
            return matched_docs[:top_k]
        
        # 没有文本匹配，再进行向量相似度计算
        results = []
        try:
            # 只在需要时才向量化查询
            query_vector = self.vector_service.vectorize(query)
            
            # 使用过滤后的文档进行向量计算
            for doc in filtered_docs:
                # 计算向量相似度
                vector_similarity = self.vector_service.calculate_similarity(
                    query_vector, 
                    doc["vector"]
                )
                
                # 保存结果，包含扩展的元数据
                results.append({
                    "document_id": doc["id"],
                    "filename": doc["filename"],
                    "content": doc["content"][:200] + "..." if len(doc["content"]) > 200 else doc["content"],
                    "similarity": vector_similarity,
                    "created_at": doc["created_at"],
                    "file_type": doc.get("file_type", "unknown"),
                    "source": doc.get("source", "unknown"),
                    "file_size": doc.get("file_size", 0)
                })
            
            # 按相似度排序
            results.sort(key=lambda x: x["similarity"], reverse=True)
            
            # 不需要过滤阈值，直接返回前top_k结果
            return results[:top_k]
        except Exception as e:
            # 发生错误时，返回过滤后的文档
            return [{
                "document_id": doc["id"],
                "filename": doc["filename"],
                "content": doc["content"][:200] + "..." if len(doc["content"]) > 200 else doc["content"],
                "similarity": 0.5,  # 默认相似度
                "created_at": doc["created_at"],
                "file_type": doc.get("file_type", "unknown"),
                "source": doc.get("source", "unknown"),
                "file_size": doc.get("file_size", 0)
            } for doc in filtered_docs[:top_k]]
