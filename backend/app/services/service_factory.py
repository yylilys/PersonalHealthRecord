from app.services.vector_service import VectorService
from app.services.document_service import DocumentService
from app.services.search_service import SearchService
from app.services.oss_service import OSSService
from app.services.interfaces import (
    VectorServiceInterface,
    DocumentServiceInterface,
    SearchServiceInterface,
    OSSServiceInterface
)

class ServiceFactory:
    """服务工厂，用于创建和管理服务实例"""
    
    def __init__(self):
        self.services = {}
    
    def get_vector_service(self) -> VectorServiceInterface:
        """获取向量服务实例"""
        if "vector_service" not in self.services:
            self.services["vector_service"] = VectorService()
        return self.services["vector_service"]
    
    def get_oss_service(self) -> OSSServiceInterface:
        """获取OSS服务实例"""
        if "oss_service" not in self.services:
            self.services["oss_service"] = OSSService()
        return self.services["oss_service"]
    
    def get_document_service(self) -> DocumentServiceInterface:
        """获取文档服务实例"""
        if "document_service" not in self.services:
            vector_service = self.get_vector_service()
            self.services["document_service"] = DocumentService(vector_service)
        return self.services["document_service"]
    
    def get_search_service(self) -> SearchServiceInterface:
        """获取搜索服务实例"""
        if "search_service" not in self.services:
            document_service = self.get_document_service()
            vector_service = self.get_vector_service()
            self.services["search_service"] = SearchService(document_service, vector_service)
        return self.services["search_service"]
    
    def reset(self) -> None:
        """重置所有服务实例"""
        self.services.clear()

# 创建全局服务工厂实例
service_factory = ServiceFactory()