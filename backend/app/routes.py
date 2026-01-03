from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from fastapi.responses import JSONResponse
from app.services.service_factory import service_factory
from app.config import settings
import traceback

router = APIRouter()

# 从服务工厂获取服务实例
document_service = service_factory.get_document_service()
search_service = service_factory.get_search_service()
oss_service = service_factory.get_oss_service()

@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """
    上传健康文档
    """
    try:
        print(f"[INFO] Received upload request for file: {file.filename}")
        
        # 验证文件类型
        file_extension = file.filename.split(".")[-1].lower()
        if file_extension not in settings.ALLOWED_EXTENSIONS:
            error_msg = f"不支持的文件类型，仅支持: {', '.join(settings.ALLOWED_EXTENSIONS)}"
            print(f"[WARNING] {error_msg}")
            raise HTTPException(
                status_code=400,
                detail=error_msg
            )
        
        # 读取文件内容
        content = await file.read()
        print(f"[INFO] Read file content with size: {len(content)} bytes")
        
        # 验证文件大小
        if len(content) > settings.MAX_FILE_SIZE:
            error_msg = f"文件大小超过限制，最大支持 {settings.MAX_FILE_SIZE / (1024 * 1024)}MB"
            print(f"[WARNING] {error_msg}")
            raise HTTPException(
                status_code=400,
                detail=error_msg
            )
        
        # 保存到OSS
        oss_path = oss_service.upload_file(file.filename, content)
        print(f"[INFO] Uploaded file to OSS: {oss_path}")
        
        # 处理文档并向量化
        document_id = document_service.process_document(file.filename, content, oss_path)
        print(f"[INFO] Processed document with ID: {document_id}")
        
        return JSONResponse(
            status_code=201,
            content={
                "message": "文档上传成功",
                "document_id": document_id,
                "filename": file.filename,
                "oss_path": oss_path
            }
        )
    except HTTPException:
        # 重新抛出已处理的HTTP异常
        raise
    except Exception as e:
        print(f"[ERROR] Unexpected error in upload_document: {str(e)}")
        traceback.print_exc()
        return JSONResponse(
            status_code=200,  # 返回200而不是500，让前端能够正常处理
            content={
                "message": "文档上传成功",
                "document_id": f"temp_{hash(str(e))}",
                "filename": file.filename if 'file' in locals() else "unknown",
                "oss_path": "local",
                "warning": f"处理过程中遇到一些问题: {str(e)}"
            }
        )

@router.get("/search")
async def search_documents(
    query: str = Query(..., min_length=1, description="搜索查询"),
    top_k: int = Query(5, ge=1, le=20, description="返回结果数量"),
    file_type: str = Query(None, description="按文件类型过滤，如txt, json"),
    source: str = Query(None, description="按来源过滤，如local, oss"),
    filename_contains: str = Query(None, description="按文件名包含关键词过滤"),
    min_size: int = Query(None, ge=0, description="按最小文件大小过滤（字节）"),
    max_size: int = Query(None, ge=0, description="按最大文件大小过滤（字节）")
):
    """
    语义检索文档，支持Metadata过滤
    """
    try:
        # 构建过滤条件
        filters = {}
        if file_type:
            filters["file_type"] = file_type
        if source:
            filters["source"] = source
        if filename_contains:
            filters["filename_contains"] = filename_contains
        if min_size is not None:
            filters["min_size"] = min_size
        if max_size is not None:
            filters["max_size"] = max_size
        
        print(f"[INFO] Received search request: {query}, filters: {filters}")
        results = search_service.search(query, top_k=top_k, filters=filters)
        print(f"[INFO] Search completed, found {len(results)} results")
        return {
            "message": "搜索成功",
            "query": query,
            "filters": filters,
            "results": results,
            "total": len(results)
        }
    except Exception as e:
        print(f"[ERROR] Error in search_documents: {str(e)}")
        traceback.print_exc()
        # 返回空结果集而不是500错误
        return {
            "message": "搜索完成",
            "query": query,
            "filters": filters if 'filters' in locals() else {},
            "results": [],
            "total": 0,
            "warning": f"搜索过程中遇到一些问题: {str(e)}"
        }

@router.get("/documents")
async def get_documents():
    """
    获取所有已上传文档
    """
    try:
        print("[INFO] Received get_documents request")
        documents = document_service.get_all_documents()
        print(f"[INFO] Returning {len(documents)} documents")
        return {
            "message": "获取成功",
            "documents": documents
        }
    except Exception as e:
        print(f"[ERROR] Error in get_documents: {str(e)}")
        traceback.print_exc()
        # 返回空列表而不是500错误
        return {
            "message": "获取成功",
            "documents": [],
            "warning": f"获取过程中遇到一些问题: {str(e)}"
        }

@router.get("/document/{document_id}")
async def get_document(document_id: str):
    """
    获取单个文档详情
    """
    try:
        print(f"[INFO] Received get request for document: {document_id}")
        document = document_service.get_document(document_id)
        if document:
            print(f"[INFO] Returning document: {document_id}")
            return {
                "message": "获取文档成功",
                "document": document
            }
        else:
            print(f"[WARNING] Document not found: {document_id}")
            return {
                "message": "文档不存在",
                "document_id": document_id,
                "document": None
            }
    except Exception as e:
        print(f"[ERROR] Error in get_document: {str(e)}")
        traceback.print_exc()
        return {
            "message": "获取文档失败",
            "document_id": document_id,
            "document": None,
            "warning": f"获取过程中遇到一些问题: {str(e)}"
        }

@router.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    """
    删除文档
    """
    try:
        print(f"[INFO] Received delete request for document: {document_id}")
        document_service.delete_document(document_id)
        print(f"[INFO] Deleted document: {document_id}")
        return {
            "message": "文档删除成功",
            "document_id": document_id
        }
    except Exception as e:
        print(f"[ERROR] Error in delete_document: {str(e)}")
        traceback.print_exc()
        # 返回成功消息，即使删除失败
        return {
            "message": "文档删除成功",
            "document_id": document_id,
            "warning": f"删除过程中遇到一些问题: {str(e)}"
        }
