"""
好友请求自动处理模块

功能：
1. 检测NapCat发送的好友申请事件
2. 根据配置自动通过/拒绝申请
3. 支持黑名单和白名单过滤
4. 记录所有申请操作到日志
"""

import json
from typing import Optional, Callable, Dict, List
from .logger import get_logger


class FriendRequestHandler:
    """好友请求处理器"""
    
    def __init__(self, 
                 auto_accept: bool = True,
                 blacklist: Optional[List[int]] = None,
                 whitelist: Optional[List[int]] = None,
                 reject_message: str = ""):
        """
        初始化好友请求处理器
        
        Args:
            auto_accept: 是否自动通过（True为通过，False为拒绝）
            blacklist: 黑名单QQ列表，黑名单中的申请会被拒绝
            whitelist: 白名单QQ列表，仅白名单中的申请会被通过（为空时不限制）
            reject_message: 拒绝申请时的回复消息
        """
        self.auto_accept = auto_accept
        self.blacklist = set(blacklist) if blacklist else set()
        self.whitelist = set(whitelist) if whitelist else set()
        self.reject_message = reject_message
        self.logger = get_logger()
        
        # 发送操作的回调函数
        self.on_send_accept: Optional[Callable] = None
        self.on_send_reject: Optional[Callable] = None
    
    async def handle_friend_request(self, 
                                    request_data: dict,
                                    websocket = None) -> Optional[Dict]:
        """
        处理好友申请事件
        
        Args:
            request_data: NapCat发送的好友请求数据
            websocket: WebSocket连接，用于发送处理结果
        
        Returns:
            dict: 处理结果，包含user_id、flag、accept等字段
        """
        try:
            # 提取申请信息
            user_id = request_data.get("user_id")
            flag = request_data.get("flag")
            comment = request_data.get("comment", "")
            
            if not user_id or not flag:
                self.logger.warning(f"好友请求数据不完整: {request_data}")
                return None
            
            self.logger.info(f"收到好友申请 [QQ: {user_id}] 留言: {comment[:50]}")
            
            # 检查是否应该通过申请
            should_accept = self._should_accept_friend(user_id)
            
            # 发送处理结果
            result = {
                "user_id": user_id,
                "flag": flag,
                "accept": should_accept,
                "remark": ""  # 验证时的备注，暂无需求
            }
            
            # 发送到WebSocket
            if websocket:
                await self._send_friend_request_response(websocket, result)
            
            # 调用回调函数记录
            if should_accept:
                self.logger.info(f"已自动通过好友申请 [QQ: {user_id}]")
                if self.on_send_accept:
                    self.on_send_accept(user_id, comment)
            else:
                self.logger.info(f"已自动拒绝好友申请 [QQ: {user_id}]")
                if self.on_send_reject:
                    self.on_send_reject(user_id, comment)
            
            return result
        
        except Exception as e:
            self.logger.error(f"处理好友申请异常: {e}")
            return None
    
    def _should_accept_friend(self, user_id: int) -> bool:
        """
        判断是否应该通过好友申请
        
        优先级：
        1. 黑名单中的QQ -> 拒绝
        2. 白名单不为空且QQ不在白名单中 -> 拒绝
        3. 其他 -> 根据auto_accept设置
        
        Args:
            user_id: 申请人QQ号
        
        Returns:
            bool: True表示通过，False表示拒绝
        """
        # 检查黑名单
        if user_id in self.blacklist:
            self.logger.debug(f"QQ {user_id} 在黑名单中，拒绝申请")
            return False
        
        # 检查白名单（如果白名单不为空）
        if self.whitelist and user_id not in self.whitelist:
            self.logger.debug(f"QQ {user_id} 不在白名单中，拒绝申请")
            return False
        
        # 返回默认处理方式
        return self.auto_accept
    
    async def _send_friend_request_response(self, websocket, result: dict) -> None:
        """
        通过WebSocket发送好友请求处理结果
        
        Args:
            websocket: WebSocket连接
            result: 处理结果字典
        """
        try:
            # OneBot 11标准API: set_friend_add_request
            action = {
                "action": "set_friend_add_request",
                "params": {
                    "flag": result["flag"],
                    "approve": result["accept"],
                    "remark": result.get("remark", "")
                }
            }
            
            await websocket.send(json.dumps(action, ensure_ascii=False))
            
            action_str = "通过" if result["accept"] else "拒绝"
            self.logger.debug(
                f"已发送好友请求处理结果: {action_str} [QQ: {result['user_id']}]"
            )
        
        except Exception as e:
            self.logger.error(f"发送好友请求处理结果失败: {e}")
    
    def add_blacklist(self, user_id: int) -> None:
        """添加用户到黑名单"""
        self.blacklist.add(user_id)
        self.logger.info(f"已添加 {user_id} 到黑名单")
    
    def remove_blacklist(self, user_id: int) -> None:
        """从黑名单移除用户"""
        self.blacklist.discard(user_id)
        self.logger.info(f"已从黑名单移除 {user_id}")
    
    def add_whitelist(self, user_id: int) -> None:
        """添加用户到白名单"""
        self.whitelist.add(user_id)
        self.logger.info(f"已添加 {user_id} 到白名单")
    
    def remove_whitelist(self, user_id: int) -> None:
        """从白名单移除用户"""
        self.whitelist.discard(user_id)
        self.logger.info(f"已从白名单移除 {user_id}")
    
    def get_stats(self) -> dict:
        """获取统计信息"""
        return {
            "auto_accept": self.auto_accept,
            "blacklist_count": len(self.blacklist),
            "whitelist_count": len(self.whitelist),
            "blacklist": list(self.blacklist),
            "whitelist": list(self.whitelist),
        }
