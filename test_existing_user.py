#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
简化测试 - 使用现有用户测试token记录
"""

import requests
import json

def test_existing_user_token():
    """使用现有用户测试token记录"""
    base_url = "http://127.0.0.1:5001"
    
    # 使用已知存在的用户登录
    print("=== 使用现有用户登录 ===")
    login_data = {
        "identifier": "bba",  # 从数据库中可以看到这个用户存在
        "password": "123456"   # 使用默认密码
    }
    
    session = requests.Session()
    try:
        response = session.post(f"{base_url}/login", json=login_data)
        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print("✅ 用户登录成功")
                user_info = result.get("user")
                user_id = user_info.get('user_id')
                print(f"   用户ID: {user_id}")
                print(f"   用户名: {user_info.get('username')}")
            else:
                print(f"❌ 登录失败: {result.get('message')}")
                return
        else:
            print(f"❌ 登录请求失败: {response.status_code}")
            print(f"   响应: {response.text}")
            return
    except Exception as e:
        print(f"❌ 登录异常: {str(e)}")
        return
    
    # 发送测试消息
    print("\n=== 发送测试消息 ===")
    chat_data = {
        "session_id": f"test-session-{user_id}",
        "message": "请告诉我今天的天气如何？",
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
            # 读取一些响应数据
            message_count = 0
            for line in response.iter_lines():
                if line and message_count < 5:  # 只读取前几条消息
                    line_str = line.decode('utf-8')
                    if line_str.startswith('data: ') and '[DONE]' not in line_str:
                        try:
                            data = json.loads(line_str[6:])
                            if 'content' in data:
                                print(f"   收到AI响应: {data['content'][:50]}...")
                                message_count += 1
                        except:
                            pass
                    elif '[DONE]' in line_str:
                        print("   对话完成")
                        break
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
            
            # 验证token数量是否增加
            if result.get('total_tokens', 0) > 0:
                print("✅ Token记录功能正常工作")
            else:
                print("⚠️  Token数量为0，可能记录未生效")
        else:
            print(f"❌ 获取token使用汇总失败: {response.status_code}")
            print(f"   响应内容: {response.text}")
            
    except Exception as e:
        print(f"❌ 检查token记录异常: {str(e)}")

if __name__ == '__main__':
    print("开始测试现有用户的token记录功能...")
    test_existing_user_token()
    print("\n测试完成！")