#!/usr/bin/env python3
"""
Message Flow Test - Simulate a private message and verify the entire processing flow
"""

import sys
import os
import asyncio
import json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

async def test_message_flow():
    """Test the complete message flow"""
    print("\n" + "="*70)
    print("QQ Robot - Message Flow Test")
    print("="*70 + "\n")
    
    # Initialize ChatManager
    print("[INIT] Initializing ChatManager...")
    try:
        from function.chat_manager import ChatManager
        chat_manager = ChatManager()
        print("[OK] ChatManager initialized successfully\n")
    except Exception as e:
        print(f"[ERROR] ChatManager initialization failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Simulate a private message
    test_user_qq = 3338366373
    test_message = "在吗"
    
    print(f"[TEST] Simulating private message from user {test_user_qq}")
    print(f"[TEST] Message content: '{test_message}'\n")
    
    # Process the message
    print("[PROCESS] Calling handle_private_message...\n")
    print("-" * 70)
    
    try:
        # This should trigger all the print statements we added
        bot_reply = await chat_manager.handle_private_message(
            user_qq=test_user_qq,
            message=test_message,
            skill_name="songong"
        )
        
        print("-" * 70)
        print(f"\n[RESULT] Bot reply: {bot_reply}\n")
        
        if bot_reply:
            print("[OK] Message processed successfully!")
            print(f"[OK] Bot generated a reply: '{bot_reply}'")
            
            # Check if conversation was saved
            from pathlib import Path
            from datetime import datetime
            today = datetime.now().strftime("%Y-%m-%d")
            msg_file = chat_manager.memory_manager.get_user_dir(test_user_qq) / f"{today}.md"
            
            if msg_file.exists():
                print(f"[OK] Conversation saved to: {msg_file}")
                with open(msg_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    print(f"[OK] File content length: {len(content)} chars")
            else:
                print(f"[WARNING] Conversation file not found at {msg_file}")
            
            return True
        else:
            print("[ERROR] Bot did not generate a reply")
            return False
    
    except Exception as e:
        print("-" * 70)
        print(f"\n[ERROR] Message processing failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    result = asyncio.run(test_message_flow())
    
    print("\n" + "="*70)
    if result:
        print("TEST PASSED - All components working correctly!")
    else:
        print("TEST FAILED - See error details above")
    print("="*70 + "\n")
    
    sys.exit(0 if result else 1)
