import oss2
from app.config import settings
import os
from app.services.interfaces import OSSServiceInterface

class OSSService(OSSServiceInterface):
    def __init__(self):
        # 检查OSS配置是否完整
        self.oss_enabled = (
            settings.ALIBABA_CLOUD_ACCESS_KEY_ID and
            settings.ALIBABA_CLOUD_ACCESS_KEY_SECRET and
            settings.ALIBABA_CLOUD_OSS_BUCKET and
            settings.ALIBABA_CLOUD_OSS_ENDPOINT
        )
        
        self.auth = None
        self.bucket = None
        
        if self.oss_enabled:
            try:
                # 尝试初始化OSS客户端
                self.auth = oss2.Auth(
                    settings.ALIBABA_CLOUD_ACCESS_KEY_ID,
                    settings.ALIBABA_CLOUD_ACCESS_KEY_SECRET
                )
                self.bucket = oss2.Bucket(
                    self.auth,
                    settings.ALIBABA_CLOUD_OSS_ENDPOINT,
                    settings.ALIBABA_CLOUD_OSS_BUCKET
                )
                print("INFO: OSS service initialized successfully")
            except Exception as e:
                # OSS初始化失败，降级到本地存储
                print(f"WARNING: OSS initialization failed: {e}")
                print("WARNING: Falling back to local storage")
                self.oss_enabled = False
                self.auth = None
                self.bucket = None
        else:
            # OSS未配置，使用本地存储
            print("WARNING: OSS not configured, using local storage")
        
        # 创建本地存储目录（用于在没有OSS时存储文件）
        if not self.oss_enabled:
            self.local_storage_path = os.path.join(settings.VECTOR_STORE_PATH, "uploads")
            os.makedirs(self.local_storage_path, exist_ok=True)
    
    def upload_file(self, filename: str, content: bytes) -> str:
        """
        上传文件到OSS（如果配置了OSS），否则保存到本地存储
        
        Args:
            filename: 文件名
            content: 文件内容
            
        Returns:
            文件路径
        """
        # 生成文件路径
        file_path = f"health_docs/{filename}"
        
        if self.oss_enabled and self.bucket:
            try:
                # 上传文件到OSS
                self.bucket.put_object(file_path, content)
            except Exception as e:
                print(f"WARNING: OSS upload failed: {e}, saving to local storage")
                # 降级到本地存储
                local_file_path = os.path.join(self.local_storage_path, filename)
                with open(local_file_path, "wb") as f:
                    f.write(content)
                return f"local://{local_file_path}"
        else:
            # 保存到本地存储
            local_file_path = os.path.join(self.local_storage_path, filename)
            with open(local_file_path, "wb") as f:
                f.write(content)
            return f"local://{local_file_path}"
        
        return file_path
    
    def download_file(self, file_path: str) -> bytes:
        """
        从OSS下载文件（如果配置了OSS），否则从本地存储读取
        
        Args:
            file_path: 文件路径
            
        Returns:
            文件内容
        """
        if self.oss_enabled and self.bucket and not file_path.startswith("local://"):
            try:
                result = self.bucket.get_object(file_path)
                return result.read()
            except Exception as e:
                print(f"WARNING: OSS download failed: {e}")
                return b""
        elif file_path.startswith("local://"):
            # 从本地存储读取
            local_path = file_path.replace("local://", "")
            if os.path.exists(local_path):
                with open(local_path, "rb") as f:
                    return f.read()
        return b""
    
    def delete_file(self, file_path: str) -> bool:
        """
        从OSS删除文件（如果配置了OSS），否则从本地存储删除
        
        Args:
            file_path: 文件路径
            
        Returns:
            是否删除成功
        """
        if self.oss_enabled and self.bucket and not file_path.startswith("local://"):
            try:
                result = self.bucket.delete_object(file_path)
                return result.status == 204
            except Exception as e:
                print(f"WARNING: OSS delete failed: {e}")
                return False
        elif file_path.startswith("local://"):
            # 从本地存储删除
            local_path = file_path.replace("local://", "")
            if os.path.exists(local_path):
                try:
                    os.remove(local_path)
                    return True
                except Exception as e:
                    print(f"WARNING: Local file delete failed: {e}")
                    return False
        return True
