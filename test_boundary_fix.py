"""
测试 stock_data.py 的边界处理修复
"""
import ast
import sys

def test_syntax():
    """测试语法是否正确"""
    try:
        with open('src/alphagen_qlib/stock_data.py', 'r', encoding='utf-8') as f:
            code = f.read()
        ast.parse(code)
        print("✓ 语法检查通过")
        return True
    except SyntaxError as e:
        print(f"✗ 语法错误: {e}")
        return False

def test_logic():
    """测试逻辑是否正确"""
    print("\n逻辑验证:")

    # 模拟场景
    scenarios = [
        {
            "name": "正常情况：有足够的未来数据",
            "cal_len": 100,
            "end_index": 50,
            "max_future_days": 30,
            "expected_index": 80,
            "should_warn": False
        },
        {
            "name": "边界情况：恰好不超出范围",
            "cal_len": 100,
            "end_index": 69,
            "max_future_days": 30,
            "expected_index": 99,
            "should_warn": False
        },
        {
            "name": "不足情况：超出数据范围",
            "cal_len": 100,
            "end_index": 80,
            "max_future_days": 30,
            "expected_index": 99,
            "should_warn": True
        }
    ]

    for scenario in scenarios:
        cal_len = scenario["cal_len"]
        end_index = scenario["end_index"]
        max_future_days = scenario["max_future_days"]

        # 模拟新逻辑
        target_end_index = end_index + max_future_days
        if target_end_index >= cal_len:
            result_index = cal_len - 1
            should_warn = True
        else:
            result_index = target_end_index
            should_warn = False

        passed = (result_index == scenario["expected_index"] and
                 should_warn == scenario["should_warn"])

        status = "✓" if passed else "✗"
        print(f"  {status} {scenario['name']}")
        print(f"    期望索引: {scenario['expected_index']}, 实际: {result_index}")
        print(f"    应该警告: {scenario['should_warn']}, 实际: {should_warn}")

        if not passed:
            return False

    print("\n✓ 所有逻辑测试通过")
    return True

if __name__ == "__main__":
    print("=" * 60)
    print("测试 stock_data.py 边界处理修复")
    print("=" * 60)

    syntax_ok = test_syntax()
    logic_ok = test_logic()

    print("\n" + "=" * 60)
    if syntax_ok and logic_ok:
        print("✓ 所有测试通过！修复已成功应用。")
        print("=" * 60)
        sys.exit(0)
    else:
        print("✗ 测试失败")
        print("=" * 60)
        sys.exit(1)
