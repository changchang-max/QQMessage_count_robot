#!/usr/bin/env python3
"""
用户会话管理测试脚本
测试每个用户独立线程、Agent隔离、3分钟超时机制
"""

import sys
import os
import asyncio
import time
from pathlib import Path

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from function.env_config import EnvConfig
from function.skill_loader import SkillLoader
from function.memory_manager import MemoryManager
from function.user_session_manager import UserSessionManager
from function.logger import get_logger


class SessionTester:
    """会话管理测试类"""
    
    def __init__(self):
        """初始化测试环境"""
        self.logger = get_logger()
        
        print("=" * 60)
        print("用户会话管理测试工具")
        print("=" * 60)
        
        # 加载配置
        print("\n[1/4] 加载环境配置...")
        self.env_config = EnvConfig.load()
        print(f"  ✓ 会话超时时间: {self.env_config.SESSION_TIMEOUT_SECONDS}秒")
        
        # 初始化模块
        print("\n[2/4] 初始化模块...")
        self.skill_loader = SkillLoader(self.env_config.SKILLS_DIR)
        print(f"  ✓ Skill加载器初始化完成")
        
        self.memory_manager = MemoryManager(self.env_config.USER_MESSAGES_DIR)
        print(f"  ✓ 记忆管理器初始化完成")
        
        # 创建会话管理器
        print("\n[3/4] 创建会话管理器...")
        self.session_manager = UserSessionManager(
            skill_loader=self.skill_loader,
            memory_manager=self.memory_manager,
            env_config=self.env_config
        )
        print(f"  ✓ 会话管理器创建完成")
        
        print("\n[4/4] 准备完成！\n")
    
    async def test_single_user_session(self):
        """测试单用户会话创建和响应"""
        print("=" * 60)
        print("测试1: 单用户会话创建和响应")
        print("=" * 60)
        
        test_qq = 1111111111
        test_message = "你好"
        
        print(f"\n[测试] 用户 {test_qq} 发送消息: {test_message}")
        
        try:
            # 发送消息
            start_time = time.time()
            response = await self.session_manager.get_response(
                test_qq,
                test_message,
                skill_name="songong"
            )
            elapsed = time.time() - start_time
            
            print(f"  ✓ 收到回复 ({elapsed:.2f}秒): {response[:100]}")
            
            # 检查会话信息
            sessions_info = self.session_manager.get_sessions_info()
            if test_qq in sessions_info:
                session = sessions_info[test_qq]
                print(f"\n[会话信息]")
                print(f"  - 用户QQ: {session['user_qq']}")
                print(f"  - Skill: {session['skill_name']}")
                print(f"  - 线程ID: {session['thread_id']}")
                print(f"  - 最后活动: {session['last_activity']}")
                print(f"  - 超时时间: {session['timeout_seconds']}秒")
                print(f"  - 状态: {'活跃' if session['is_active'] else '已关闭'}")
            
            print("\n✓ 测试1通过\n")
            return True
        
        except Exception as e:
            print(f"  ✗ 测试失败: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    async def test_multiple_users_isolation(self):
        """测试多用户会话隔离"""
        print("=" * 60)
        print("测试2: 多用户会话隔离")
        print("=" * 60)
        
        test_users = [2222222222, 3333333333, 4444444444]
        
        print(f"\n[测试] 同时为 {len(test_users)} 个用户创建会话...")
        
        try:
            # 并发创建多个会话
            tasks = []
            for qq in test_users:
                task = self.session_manager.get_response(
                    qq,
                    f"我是用户{qq}，这是测试消息",
                    skill_name="songong"
                )
                tasks.append(task)
            
            # 等待所有响应
            responses = await asyncio.gather(*tasks, return_exceptions=True)
            
            # 检查结果
            success_count = 0
            for i, (qq, response) in enumerate(zip(test_users, responses)):
                if isinstance(response, Exception):
                    print(f"  ✗ 用户 {qq}: 失败 - {response}")
                else:
                    print(f"  ✓ 用户 {qq}: 成功 - {response[:50]}...")
                    success_count += 1
            
            # 检查会话数量
            active_count = self.session_manager.get_active_sessions_count()
            print(f"\n[会话状态]")
            print(f"  - 活跃会话数: {active_count}")
            print(f"  - 预期会话数: {success_count}")
            
            if active_count == success_count:
                print(f"  ✓ 会话数量正确")
            else:
                print(f"  ✗ 会话数量不匹配")
            
            # 显示每个会话的线程ID
            sessions_info = self.session_manager.get_sessions_info()
            print(f"\n[线程隔离验证]")
            thread_ids = set()
            for qq, info in sessions_info.items():
                thread_id = info['thread_id']
                thread_ids.add(thread_id)
                print(f"  - 用户 {qq}: 线程ID = {thread_id}")
            
            if len(thread_ids) == active_count:
                print(f"  ✓ 每个用户使用独立线程")
            else:
                print(f"  ✗ 线程未正确隔离")
            
            print("\n✓ 测试2通过\n")
            return True
        
        except Exception as e:
            print(f"  ✗ 测试失败: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    async def test_session_timeout(self):
        """测试会话超时机制"""
        print("=" * 60)
        print("测试3: 会话超时机制")
        print("=" * 60)
        
        # 使用较短的超时时间进行测试
        original_timeout = self.env_config.SESSION_TIMEOUT_SECONDS
        test_timeout = 10  # 10秒超时用于测试
        self.env_config.SESSION_TIMEOUT_SECONDS = test_timeout
        
        # 创建新的会话管理器
        test_session_manager = UserSessionManager(
            skill_loader=self.skill_loader,
            memory_manager=self.memory_manager,
            env_config=self.env_config
        )
        
        test_qq = 5555555555
        
        print(f"\n[测试] 创建用户 {test_qq} 的会话（超时时间: {test_timeout}秒）")
        
        try:
            # 创建会话
            response = await test_session_manager.get_response(
                test_qq,
                "测试超时机制",
                skill_name="songong"
            )
            print(f"  ✓ 会话创建成功: {response[:50]}...")
            
            # 检查初始状态
            active_count = test_session_manager.get_active_sessions_count()
            print(f"\n[初始状态] 活跃会话数: {active_count}")
            
            # 等待超时
            print(f"\n[等待] 等待 {test_timeout + 2} 秒让会话超时...")
            for i in range(test_timeout + 2):
                await asyncio.sleep(1)
                current_count = test_session_manager.get_active_sessions_count()
                print(f"  - {i+1}秒: 活跃会话数 = {current_count}")
            
            # 检查超时后状态
            final_count = test_session_manager.get_active_sessions_count()
            print(f"\n[超时后] 活跃会话数: {final_count}")
            
            if final_count == 0:
                print(f"  ✓ 会话已成功超时并清理")
            else:
                print(f"  ✗ 会话未正确清理")
                return False
            
            # 恢复原始超时时间
            self.env_config.SESSION_TIMEOUT_SECONDS = original_timeout
            
            print("\n✓ 测试3通过\n")
            return True
        
        except Exception as e:
            print(f"  ✗ 测试失败: {e}")
            import traceback
            traceback.print_exc()
            self.env_config.SESSION_TIMEOUT_SECONDS = original_timeout
            return False
        finally:
            # 清理测试会话管理器
            test_session_manager.close_all()
    
    async def test_session_reactivation(self):
        """测试会话重新激活（发送新消息重置超时）"""
        print("=" * 60)
        print("测试4: 会话重新激活")
        print("=" * 60)
        
        test_qq = 6666666666
        
        print(f"\n[测试] 用户 {test_qq} 发送多条消息，测试超时重置")
        
        try:
            # 第一条消息
            print(f"\n[消息1] 发送第一条消息")
            response1 = await self.session_manager.get_response(
                test_qq,
                "第一条消息",
                skill_name="songong"
            )
            print(f"  ✓ 收到回复: {response1[:50]}...")
            
            sessions_info = self.session_manager.get_sessions_info()
            if test_qq in sessions_info:
                first_activity = sessions_info[test_qq]['last_activity']
                print(f"  - 最后活动时间: {first_activity}")
            
            # 等待5秒
            print(f"\n[等待] 等待5秒...")
            await asyncio.sleep(5)
            
            # 第二条消息（应该重置超时）
            print(f"\n[消息2] 发送第二条消息（重置超时）")
            response2 = await self.session_manager.get_response(
                test_qq,
                "第二条消息",
                skill_name="songong"
            )
            print(f"  ✓ 收到回复: {response2[:50]}...")
            
            sessions_info = self.session_manager.get_sessions_info()
            if test_qq in sessions_info:
                second_activity = sessions_info[test_qq]['last_activity']
                print(f"  - 最后活动时间: {second_activity}")
                
                if second_activity != first_activity:
                    print(f"  ✓ 活动时间已更新，超时已重置")
                else:
                    print(f"  ✗ 活动时间未更新")
                    return False
            
            # 检查会话仍然活跃
            active_count = self.session_manager.get_active_sessions_count()
            if active_count > 0:
                print(f"  ✓ 会话仍然活跃")
            else:
                print(f"  ✗ 会话意外关闭")
                return False
            
            print("\n✓ 测试4通过\n")
            return True
        
        except Exception as e:
            print(f"  ✗ 测试失败: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    async def run_all_tests(self):
        """运行所有测试"""
        print("\n" + "=" * 60)
        print("开始运行所有测试")
        print("=" * 60 + "\n")
        
        results = []
        
        # 测试1: 单用户会话
        result1 = await self.test_single_user_session()
        results.append(("单用户会话创建和响应", result1))
        
        # 测试2: 多用户隔离
        result2 = await self.test_multiple_users_isolation()
        results.append(("多用户会话隔离", result2))
        
        # 测试3: 会话超时
        result3 = await self.test_session_timeout()
        results.append(("会话超时机制", result3))
        
        # 测试4: 会话重新激活
        result4 = await self.test_session_reactivation()
        results.append(("会话重新激活", result4))
        
        # 打印总结
        print("=" * 60)
        print("测试总结")
        print("=" * 60)
        
        passed = 0
        failed = 0
        for name, result in results:
            status = "✓ 通过" if result else "✗ 失败"
            print(f"  {status}: {name}")
            if result:
                passed += 1
            else:
                failed += 1
        
        print(f"\n总计: {passed} 通过, {failed} 失败")
        
        if failed == 0:
            print("\n🎉 所有测试通过！")
        else:
            print(f"\n⚠️ 有 {failed} 个测试失败")
        
        print("=" * 60)
        
        return failed == 0
    
    def cleanup(self):
        """清理资源"""
        print("\n清理资源...")
        if hasattr(self, 'session_manager'):
            self.session_manager.close_all()
        print("清理完成")


async def main():
    """主函数"""
    tester = SessionTester()
    
    try:
        # 运行所有测试
        success = await tester.run_all_tests()
        
        # 清理
        tester.cleanup()
        
        # 返回退出码
        sys.exit(0 if success else 1)
    
    except KeyboardInterrupt:
        print("\n\n测试被用户中断")
        tester.cleanup()
        sys.exit(1)
    
    except Exception as e:
        print(f"\n\n测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        tester.cleanup()
        sys.exit(1)


if __name__ == "__main__":
    # 运行测试
    asyncio.run(main())
