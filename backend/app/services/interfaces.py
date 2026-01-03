from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional

class VectorServiceInterface(ABC):
    """向量服务抽象接口"""
    
    @abstractmethod
    def vectorize(self, text: str) -> List[float]:
        """将文本向量化"""
        pass
    
    @abstractmethod
    def calculate_similarity(self, vector1: List[float], vector2: List[float]) -> float:
        """计算两个向量的相似度"""
        pass

class DocumentServiceInterface(ABC):
    """文档服务抽象接口"""
    
    @abstractmethod
    def process_document(self, filename: str, content: bytes, oss_path: str) -> str:
        """处理文档并向量化"""
        pass
    
    @abstractmethod
    def get_all_documents(self) -> List[Dict[str, Any]]:
        """获取所有文档"""
        pass
    
    @abstractmethod
    def get_document(self, document_id: str) -> Optional[Dict[str, Any]]:
        """获取单个文档详情"""
        pass
    
    @abstractmethod
    def delete_document(self, document_id: str) -> None:
        """删除文档"""
        pass

class SearchServiceInterface(ABC):
    """搜索服务抽象接口"""
    
    @abstractmethod
    def search(self, query: str, top_k: int = 5, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """语义检索文档"""
        pass

class OSSServiceInterface(ABC):
    """OSS服务抽象接口"""
    
    @abstractmethod
    def upload_file(self, filename: str, content: bytes) -> str:
        """上传文件"""
        pass
