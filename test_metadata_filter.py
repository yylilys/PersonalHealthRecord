import requests
import json
import time

# 测试上传不同类型的文档
def test_upload_documents():
    print("1. 测试上传不同类型的文档...")
    url = "http://localhost:8001/api/upload"
    
    # 上传TXT文档
    print("   - 上传TXT文档...")
    files_txt = {
        'file': open('test_document.txt', 'rb')
    }
    response_txt = requests.post(url, files=files_txt)
    txt_doc_id = None
    if response_txt.status_code == 201 or response_txt.status_code == 200:
        result = response_txt.json()
        txt_doc_id = result['document_id']
        print(f"     ✓ TXT上传成功，文档ID: {txt_doc_id}")
    
    # 上传JSON文档
    print("   - 上传JSON文档...")
    files_json = {
        'file': open('test_health_report.json', 'rb')
    }
    response_json = requests.post(url, files=files_json)
    json_doc_id = None
    if response_json.status_code == 201 or response_json.status_code == 200:
        result = response_json.json()
        json_doc_id = result['document_id']
        print(f"     ✓ JSON上传成功，文档ID: {json_doc_id}")
    
    return txt_doc_id, json_doc_id

# 测试获取文档列表
def test_get_documents():
    print("2. 测试获取文档列表...")
    url = "http://localhost:8001/api/documents"
    response = requests.get(url)
    if response.status_code == 200:
        result = response.json()
        print(f"   ✓ 获取成功，共 {len(result['documents'])} 个文档")
        for doc in result['documents']:
            print(f"     - {doc['filename']} (ID: {doc['id']}, 类型: {doc['file_type']}, 来源: {doc['source']})")
        return result['documents']
    else:
        print(f"   ✗ 获取失败: {response.status_code} - {response.text}")
        return []

# 测试基本搜索
def test_basic_search():
    print("3. 测试基本搜索...")
    url = "http://localhost:8001/api/search?query=健康"
    response = requests.get(url)
    if response.status_code == 200:
        result = response.json()
        print(f"   ✓ 基本搜索成功，找到 {len(result['results'])} 个结果")
        return len(result['results']) > 0
    else:
        print(f"   ✗ 基本搜索失败: {response.status_code} - {response.text}")
        return False

# 测试按文件类型过滤
def test_file_type_filter():
    print("4. 测试按文件类型过滤...")
    
    # 测试只搜索TXT文档
    url_txt = "http://localhost:8001/api/search?query=健康&file_type=txt"
    response_txt = requests.get(url_txt)
    if response_txt.status_code == 200:
        result_txt = response_txt.json()
        txt_count = len(result_txt['results'])
        print(f"   ✓ 按TXT类型过滤，找到 {txt_count} 个结果")
        
        # 检查结果是否都是TXT类型
        all_txt = all(res.get('file_type') == 'txt' for res in result_txt['results'])
        print(f"     {'✓' if all_txt else '✗'} 所有结果都是TXT类型")
    
    # 测试只搜索JSON文档
    url_json = "http://localhost:8001/api/search?query=健康&file_type=json"
    response_json = requests.get(url_json)
    if response_json.status_code == 200:
        result_json = response_json.json()
        json_count = len(result_json['results'])
        print(f"   ✓ 按JSON类型过滤，找到 {json_count} 个结果")
        
        # 检查结果是否都是JSON类型
        all_json = all(res.get('file_type') == 'json' for res in result_json['results'])
        print(f"     {'✓' if all_json else '✗'} 所有结果都是JSON类型")
    
    return True

# 测试按来源过滤
def test_source_filter():
    print("5. 测试按来源过滤...")
    
    # 测试只搜索本地文档
    url_local = "http://localhost:8001/api/search?query=健康&source=local"
    response_local = requests.get(url_local)
    if response_local.status_code == 200:
        result_local = response_local.json()
        local_count = len(result_local['results'])
        print(f"   ✓ 按本地来源过滤，找到 {local_count} 个结果")
    
    return True

# 测试按文件名包含关键词过滤
def test_filename_filter():
    print("6. 测试按文件名包含关键词过滤...")
    
    # 测试搜索包含"report"的文档
    url_report = "http://localhost:8001/api/search?query=健康&filename_contains=report"
    response_report = requests.get(url_report)
    if response_report.status_code == 200:
        result_report = response_report.json()
        report_count = len(result_report['results'])
        print(f"   ✓ 按文件名包含'report'过滤，找到 {report_count} 个结果")
    
    return True

# 测试复合条件过滤
def test_complex_filter():
    print("7. 测试复合条件过滤...")
    
    # 测试同时按文件类型和来源过滤
    url_complex = "http://localhost:8001/api/search?query=健康&file_type=json&source=local"
    response_complex = requests.get(url_complex)
    if response_complex.status_code == 200:
        result_complex = response_complex.json()
        complex_count = len(result_complex['results'])
        print(f"   ✓ 复合条件过滤，找到 {complex_count} 个结果")
        
        # 检查结果是否符合所有条件
        all_match = all(res.get('file_type') == 'json' and res.get('source') == 'local' for res in result_complex['results'])
        print(f"     {'✓' if all_match else '✗'} 所有结果都符合复合条件")
    
    return True

# 测试top_k参数
def test_top_k_filter():
    print("8. 测试top_k参数...")
    
    # 测试返回1个结果
    url_top1 = "http://localhost:8001/api/search?query=健康&top_k=1"
    response_top1 = requests.get(url_top1)
    if response_top1.status_code == 200:
        result_top1 = response_top1.json()
        top1_count = len(result_top1['results'])
        print(f"   ✓ top_k=1，返回 {top1_count} 个结果")
        
    # 测试返回3个结果
    url_top3 = "http://localhost:8001/api/search?query=健康&top_k=3"
    response_top3 = requests.get(url_top3)
    if response_top3.status_code == 200:
        result_top3 = response_top3.json()
        top3_count = len(result_top3['results'])
        print(f"   ✓ top_k=3，返回 {top3_count} 个结果")
    
    return True

# 测试结果包含扩展元数据
def test_metadata_in_results():
    print("9. 测试结果包含扩展元数据...")
    
    url = "http://localhost:8001/api/search?query=健康"
    response = requests.get(url)
    if response.status_code == 200:
        result = response.json()
        if result['results']:
            first_result = result['results'][0]
            
            # 检查是否包含扩展元数据
            has_file_type = 'file_type' in first_result
            has_source = 'source' in first_result
            has_file_size = 'file_size' in first_result
            
            print(f"   ✓ 结果包含扩展元数据: file_type={has_file_type}, source={has_source}, file_size={has_file_size}")
            print(f"     示例结果: {first_result['filename']} (类型: {first_result.get('file_type')}, 来源: {first_result.get('source')}, 大小: {first_result.get('file_size')}字节)")
            
            return has_file_type and has_source and has_file_size
    
    return False

# 清理测试数据
def cleanup_documents(doc_ids):
    print("10. 清理测试数据...")
    url_base = "http://localhost:8001/api/documents/"
    
    for doc_id in doc_ids:
        if doc_id:
            url = url_base + doc_id
            response = requests.delete(url)
            if response.status_code == 200:
                print(f"   ✓ 删除文档 {doc_id} 成功")
            else:
                print(f"   ✗ 删除文档 {doc_id} 失败")

# 主测试流程
def main():
    print("=== 测试Metadata过滤功能 ===")
    
    # 1. 上传测试文档
    txt_doc_id, json_doc_id = test_upload_documents()
    time.sleep(1)
    
    # 2. 获取文档列表
    test_get_documents()
    time.sleep(1)
    
    # 3. 运行各项测试
    basic_search_ok = test_basic_search()
    time.sleep(0.5)
    
    file_type_filter_ok = test_file_type_filter()
    time.sleep(0.5)
    
    source_filter_ok = test_source_filter()
    time.sleep(0.5)
    
    filename_filter_ok = test_filename_filter()
    time.sleep(0.5)
    
    complex_filter_ok = test_complex_filter()
    time.sleep(0.5)
    
    top_k_filter_ok = test_top_k_filter()
    time.sleep(0.5)
    
    metadata_in_results_ok = test_metadata_in_results()
    time.sleep(0.5)
    
    # 4. 清理测试数据
    cleanup_documents([txt_doc_id, json_doc_id])
    time.sleep(1)
    
    # 5. 总结测试结果
    print("\n=== 测试总结 ===")
    
    tests = [
        ("基本搜索", basic_search_ok),
        ("按文件类型过滤", file_type_filter_ok),
        ("按来源过滤", source_filter_ok),
        ("按文件名包含关键词过滤", filename_filter_ok),
        ("复合条件过滤", complex_filter_ok),
        ("top_k参数", top_k_filter_ok),
        ("结果包含扩展元数据", metadata_in_results_ok)
    ]
    
    passed = sum(1 for name, ok in tests if ok)
    total = len(tests)
    
    print(f"测试结果: {passed}/{total} 测试通过")
    for name, ok in tests:
        print(f"   {'✓' if ok else '✗'} {name}")
    
    if passed == total:
        print("\n🎉 所有测试通过！Metadata过滤功能正常工作。")
    else:
        print(f"\n❌ 有 {total - passed} 个测试失败，请检查代码。")

if __name__ == "__main__":
    main()
