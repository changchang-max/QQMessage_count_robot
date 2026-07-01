"""
提示词规则系统验证脚本
用于测试所有组件是否正确安装和配置
"""

import sys
from pathlib import Path


def check_file_exists(file_path: str, description: str) -> bool:
    """检查文件是否存在"""
    path = Path(file_path)
    exists = path.exists()
    status = "✅" if exists else "❌"
    print(f"{status} {description}: {file_path}")
    return exists


def check_json_valid(file_path: str, description: str) -> bool:
    """检查 JSON 文件是否有效"""
    try:
        import json
        with open(file_path, 'r', encoding='utf-8') as f:
            json.load(f)
        print(f"✅ {description} JSON 格式有效")
        return True
    except Exception as e:
        print(f"❌ {description} JSON 格式错误: {e}")
        return False


def check_python_module(module_path: str, description: str) -> bool:
    """检查 Python 模块是否可导入"""
    try:
        # 获取项目根目录
        project_root = Path(__file__).parent.parent
        sys.path.insert(0, str(project_root))
        
        # 尝试导入模块
        module_name = module_path.replace("/", ".").replace("\\", ".").replace(".py", "")
        __import__(module_name)
        print(f"✅ {description} 可成功导入")
        return True
    except ImportError as e:
        print(f"❌ {description} 导入失败: {e}")
        return False
    except Exception as e:
        print(f"⚠️  {description} 检查异常: {e}")
        return False


def check_manager_functionality() -> bool:
    """检查管理器功能"""
    try:
        from function.prompt_rules_manager import (
            get_prompt_rules_manager,
            SpecialPeriodType
        )
        
        manager = get_prompt_rules_manager()
        
        # 测试特殊时期检测
        period = manager.detect_special_period("我烦死了")
        assert period == SpecialPeriodType.FIGHTING, "特殊时期检测失败"
        print("✅ 特殊时期检测功能正常")
        
        # 测试句数约束
        constraint = manager.get_sentence_count_constraint(SpecialPeriodType.NORMAL)
        assert constraint is not None, "句数约束获取失败"
        print("✅ 句数约束获取功能正常")
        
        # 测试词频检查
        should_use = manager.should_use_word("烦死", context="日常闲聊")
        assert isinstance(should_use, bool), "词频检查失败"
        print("✅ 词频检查功能正常")
        
        return True
    except Exception as e:
        print(f"❌ 管理器功能检查失败: {e}")
        return False


def run_verification():
    """运行完整验证"""
    print("\n" + "="*60)
    print("提示词规则系统验证")
    print("="*60 + "\n")
    
    results = []
    
    # 1. 检查文件存在
    print("【1️⃣  文件完整性检查】\n")
    results.append(check_file_exists(
        "skills/exes/songong/prompt_rules.json",
        "配置文件"
    ))
    results.append(check_file_exists(
        "function/prompt_rules_manager.py",
        "管理器模块"
    ))
    results.append(check_file_exists(
        "function/prompt_rules_integration_example.py",
        "集成示例"
    ))
    results.append(check_file_exists(
        "docs/PROMPT_RULES_GUIDE.md",
        "完整文档"
    ))
    results.append(check_file_exists(
        "docs/PROMPT_RULES_QUICK_REFERENCE.md",
        "快速参考"
    ))
    
    # 2. 检查 JSON 格式
    print("\n【2️⃣  JSON 格式验证】\n")
    results.append(check_json_valid(
        "skills/exes/songong/prompt_rules.json",
        "配置文件"
    ))
    
    # 3. 检查 Python 模块
    print("\n【3️⃣  Python 模块导入测试】\n")
    results.append(check_python_module(
        "function/prompt_rules_manager",
        "规则管理器"
    ))
    results.append(check_python_module(
        "function/prompt_rules_integration_example",
        "集成示例"
    ))
    
    # 4. 检查功能
    print("\n【4️⃣  功能测试】\n")
    results.append(check_manager_functionality())
    
    # 5. 总结
    print("\n" + "="*60)
    passed = sum(results)
    total = len(results)
    print(f"验证结果: {passed}/{total} 项通过")
    
    if all(results):
        print("✅ 所有验证通过！系统已准备好使用")
    else:
        print("⚠️  存在验证失败项，请检查上述错误")
    print("="*60 + "\n")
    
    return all(results)


if __name__ == "__main__":
    success = run_verification()
    sys.exit(0 if success else 1)
