import requests
import json
import time

# 测试上传文档
def test_upload_document():
    print("1. 测试上传文档...")
    url = "http://localhost:8001/api/upload"
    files = {
        'file': open('test_document.txt', 'rb')
    }
    response = requests.post(url, files=files)
    if response.status_code == 201 or response.status_code == 200:
        result = response.json()
        print(f"   ✓ 上传成功，文档ID: {result['document_id']}")
        return result['document_id']
    else:
        print(f"   ✗ 上传失败: {response.status_code} - {response.text}")
        return None

# 测试获取文档列表
def test_get_documents():
    print("2. 测试获取文档列表...")
    url = "http://localhost:8001/api/documents"
    response = requests.get(url)
    if response.status_code == 200:
        result = response.json()
        print(f"   ✓ 获取成功，共 {len(result['documents'])} 个文档")
        for doc in result['documents']:
            print(f"     - {doc['filename']} (ID: {doc['id']})")
        return result['documents']
    else:
        print(f"   ✗ 获取失败: {response.status_code} - {response.text}")
        return []

# 测试搜索文档
def test_search_documents(query):
    print(f"3. 测试搜索文档 '{query}'...")
    url = f"http://localhost:8001/api/search?query={query}"
    response = requests.get(url)
    if response.status_code == 200:
        result = response.json()
        print(f"   ✓ 搜索成功，找到 {len(result['results'])} 个结果")
        for res in result['results']:
            print(f"     - {res['filename']} (相似度: {res['similarity']:.2f})")
        return result['results']
    else:
        print(f"   ✗ 搜索失败: {response.status_code} - {response.text}")
        return []

# 测试删除文档
def test_delete_document(document_id):
    print(f"4. 测试删除文档 {document_id}...")
    url = f"http://localhost:8001/api/documents/{document_id}"
    response = requests.delete(url)
    if response.status_code == 200:
        result = response.json()
        print(f"   ✓ 删除成功")
        return True
    else:
        print(f"   ✗ 删除失败: {response.status_code} - {response.text}")
        return False

# 主测试流程
def main():
    print("=== 测试删除文档后搜索效果 ===")
    
    # 1. 上传文档
    document_id = test_upload_document()
    if not document_id:
        return
    
    time.sleep(1)
    
    # 2. 搜索文档，确认能找到
    results_before = test_search_documents("健康")
    found_before = any(res['document_id'] == document_id for res in results_before)
    print(f"   {'✓' if found_before else '✗'} 删除前能找到文档")
    
    time.sleep(1)
    
    # 3. 删除文档
    if test_delete_document(document_id):
        time.sleep(1)
        
        # 4. 搜索文档，确认找不到
        results_after = test_search_documents("健康")
        found_after = any(res['document_id'] == document_id for res in results_after)
        print(f"   {'✓' if not found_after else '✗'} 删除后找不到文档")
        
        if not found_after:
            print("\n=== 测试成功！删除文档后搜索不再显示该文档 ===")
        else:
            print("\n=== 测试失败！删除文档后搜索仍然显示该文档 ===")
    
    # 5. 最后检查文档列表
    print("\n5. 最终文档列表...")
    test_get_documents()

if __name__ == "__main__":
    main()
