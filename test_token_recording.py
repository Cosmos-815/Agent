#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试token使用记录功能
"""

import requests
import json

def test_token_recording():
    """测试token记录功能"""
    base_url = "http://127.0.0.1:5001"
    
    # 先注册一个测试用户
    register_data = {
        "username": "token_test_user",
        "email": "token_test@example.com",
        "phone": "13800138000",
        "password": "testpassword123",
        "role": "user"
    }
    
    print("=== 注册测试用户 ===")
    try:
        response = requests.post(f"{base_url}/register", json=register_data)
        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print("✅ 用户注册成功")
                user_info = result.get("user")
                print(f"   用户ID: {user_info.get('user_id')}")
                print(f"   用户名: {user_info.get('username')}")
            else:
                print(f"❌ 注册失败: {result.get('message')}")
                return
        else:
            print(f"❌ 注册请求失败: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ 注册异常: {str(e)}")
        return
    
    # 登录获取session
    print("\n=== 用户登录 ===")
    login_data = {
        "identifier": username,
        "password": "testpassword123"
    }
    
    session = requests.Session()
    try:
        response = session.post(f"{base_url}/login", json=login_data)
        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print("✅ 用户登录成功")
            else:
                print(f"❌ 登录失败: {result.get('message')}")
                return
        else:
            print(f"❌ 登录请求失败: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ 登录异常: {str(e)}")
        return
    
    # 发送一条测试消息触发token记录
    print("\n=== 发送测试消息 ===")
    chat_data = {
        "session_id": "test-token-session",
        "message": "你好，请简单介绍一下你自己。",
        "document": None
    }
    
    try:
        response = session.post(
            f"{base_url}/chat",
            json=chat_data,
            stream=True
        )
        
        if response.status_code == 200:
            print("✅ 聊天请求发送成功")
            # 读取响应直到结束
            full_response = ""
            for line in response.iter_lines():
                if line:
                    line_str = line.decode('utf-8')
                    if line_str.startswith('data: ') and '[DONE]' not in line_str:
                        try:
                            data = json.loads(line_str[6:])  # 移除 'data: ' 前缀
                            if 'content' in data:
                                full_response += data['content']
                        except:
                            pass
                    elif '[DONE]' in line_str:
                        break
            
            print(f"   AI回复长度: {len(full_response)} 字符")
            print("✅ 聊天完成")
        else:
            print(f"❌ 聊天请求失败: {response.status_code}")
            
    except Exception as e:
        print(f"❌ 聊天异常: {str(e)}")
    
    # 检查token使用记录
    print("\n=== 检查token使用记录 ===")
    try:
        response = session.get(f"{base_url}/token-usage/summary")
        if response.status_code == 200:
            result = response.json()
            print("✅ 获取token使用汇总成功")
            print(f"   总token使用量: {result.get('total_tokens', 0)}")
            print(f"   最后更新时间: {result.get('updated_at', '未知')}")
        else:
            print(f"❌ 获取token使用汇总失败: {response.status_code}")
            print(f"   响应内容: {response.text}")
            
    except Exception as e:
        print(f"❌ 检查token记录异常: {str(e)}")

if __name__ == '__main__':
    print("开始测试token使用记录功能...")
    test_token_recording()
    print("\n测试完成！")