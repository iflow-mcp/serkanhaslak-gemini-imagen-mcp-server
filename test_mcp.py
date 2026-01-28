#!/usr/bin/env python3
import asyncio
import json
import subprocess
import sys

async def test_mcp_server():
    """测试MCP服务器"""
    try:
        print("🚀 启动MCP服务器...")
        
        # 启动服务器进程
        process = await asyncio.create_subprocess_exec(
            'node', 'build/index.js',
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd='/app/auto-mcp-upload/data/2167'
        )
        
        # 等待服务器启动
        await asyncio.sleep(2)
        
        if process.returncode is not None:
            stderr = await process.stderr.read()
            print(f"❌ 服务器启动失败: {stderr.decode()}")
            return False
        
        print("✅ MCP服务器启动成功")
        
        # 发送初始化请求
        init_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {
                    "name": "test-client",
                    "version": "1.0.0"
                }
            }
        }
        
        print("📤 发送初始化请求...")
        process.stdin.write((json.dumps(init_request) + '\n').encode())
        await process.stdin.drain()
        
        # 读取初始化响应
        response_line = await asyncio.wait_for(process.stdout.readline(), timeout=10)
        if not response_line:
            print("❌ 未收到初始化响应")
            return False
        
        init_response = json.loads(response_line.decode().strip())
        if "error" in init_response:
            print(f"❌ 初始化失败: {init_response['error']}")
            return False
        
        print("✅ 初始化成功")
        
        # 发送list_tools请求
        list_tools_request = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list",
            "params": {}
        }
        
        print("📤 发送list_tools请求...")
        process.stdin.write((json.dumps(list_tools_request) + '\n').encode())
        await process.stdin.drain()
        
        # 读取list_tools响应
        response_line = await asyncio.wait_for(process.stdout.readline(), timeout=10)
        if not response_line:
            print("❌ 未收到list_tools响应")
            return False
        
        list_tools_response = json.loads(response_line.decode().strip())
        if "error" in list_tools_response:
            print(f"❌ list_tools失败: {list_tools_response['error']}")
            return False
        
        if "result" in list_tools_response and "tools" in list_tools_response["result"]:
            tools = list_tools_response["result"]["tools"]
            print(f"🛠️  成功获取到 {len(tools)} 个工具:")
            for i, tool in enumerate(tools, 1):
                name = tool.get("name", "未知工具")
                description = tool.get("description", "无描述")
                print(f"   {i}. {name}")
                print(f"      描述: {description}")
            print("✅ 测试成功！")
            return True
        else:
            print("❌ 响应格式不正确")
            return False
        
    except asyncio.TimeoutError:
        print("❌ 请求超时")
        return False
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False
    finally:
        if 'process' in locals():
            process.terminate()
            try:
                await asyncio.wait_for(process.wait(), timeout=5)
            except asyncio.TimeoutError:
                process.kill()
                await process.wait()

if __name__ == "__main__":
    success = asyncio.run(test_mcp_server())
    sys.exit(0 if success else 1)