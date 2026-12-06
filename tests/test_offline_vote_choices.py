"""VoteChoices.remove_choice 按索引移除的回归用例（特性 014 B3 随批修复）。

历史上 remove_choice(index) 误用 list.remove(value)（以索引调用值移除），
运行时必抛 ValueError；修正为 del choices[index]。
"""

from bilibili_api.vote import VoteChoices


def test_remove_choice_by_index() -> None:
    """remove_choice 应按索引移除选项，而非误用 list.remove 抛 ValueError。"""
    choices = VoteChoices()
    choices.add_choice(desc="选项一")
    choices.add_choice(desc="选项二")
    choices.remove_choice(0)
    remaining = choices.get_choices()
    # 仅剩第二个选项
    assert "选项二" in str(remaining)
    assert "选项一" not in str(remaining)
