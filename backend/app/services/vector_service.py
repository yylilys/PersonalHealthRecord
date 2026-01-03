import requests
import json
from app.config import settings
import random
import traceback
from app.services.interfaces import VectorServiceInterface
from typing import List

class VectorService(VectorServiceInterface):
    def __init__(self):
        self.api_key = settings.BAI_LIAN_API_KEY
        self.api_url = "https://bailian.aliyuncs.com/v1/embeddings"
        self.vector_enabled = bool(self.api_key)
        print(f"[INFO] Vector service initialized. Enabled: {self.vector_enabled}")
    
    def vectorize(self, text: str) -> List[float]:
        """
        将文本向量化
        
        Args:
            text: 要向量化的文本
            
        Returns:
            向量列表
        """
        # 如果文本过长，截断处理
        if len(text) > 1000:
            text = text[:1000] + "..."
            print(f"[INFO] Truncated text to 1000 characters")
        
        try:
            if self.vector_enabled:
                print(f"[INFO] Calling vector API with text length: {len(text)}")
                # 调用百炼大模型API获取向量
                headers = {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {self.api_key}"
                }
                
                payload = {
                    "model": "text-embedding-v1",
                    "input": text
                }
                
                response = requests.post(
                    self.api_url,
                    headers=headers,
                    json=payload,
                    timeout=30  # 添加超时设置
                )
                
                print(f"[INFO] API response status: {response.status_code}")
                response.raise_for_status()
                
                # 解析响应
                result = response.json()
                vector = result["data"][0]["embedding"]
                print(f"[INFO] Generated vector from API with length: {len(vector)}")
                return vector
            else:
                # 模拟向量生成（用于测试）
                print("[INFO] Vector service not enabled, generating mock vectors")
                # 生成随机向量（长度1536，与常见嵌入模型一致）
                return [random.uniform(-1, 1) for _ in range(1536)]
        except Exception as e:
            print(f"[ERROR] Error in vectorize: {str(e)}")
            traceback.print_exc()
            # 发生错误时返回随机向量
            print("[WARNING] Falling back to mock vectors due to error")
            return [random.uniform(-1, 1) for _ in range(1536)]
    
    def calculate_similarity(self, vector1: List[float], vector2: List[float]) -> float:
        """
        计算两个向量的余弦相似度
        
        Args:
            vector1: 向量1
            vector2: 向量2
            
        Returns:
            相似度分数
        """
        try:
            # 确保两个向量长度相同
            min_length = min(len(vector1), len(vector2))
            vector1 = vector1[:min_length]
            vector2 = vector2[:min_length]
            
            # 计算点积
            dot_product = sum(a * b for a, b in zip(vector1, vector2))
            
            # 计算向量长度
            norm1 = sum(a ** 2 for a in vector1) ** 0.5
            norm2 = sum(b ** 2 for b in vector2) ** 0.5
            
            # 计算余弦相似度
            if norm1 == 0 or norm2 == 0:
                print("[WARNING] One of the vectors has zero length")
                return 0.0
            
            similarity = dot_product / (norm1 * norm2)
            print(f"[INFO] Calculated similarity: {similarity}")
            return similarity
        except Exception as e:
            print(f"[ERROR] Error calculating similarity: {str(e)}")
            traceback.print_exc()
            return 0.0
