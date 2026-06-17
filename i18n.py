"""Bilingual strings."""

STRINGS = {
    "zh": {
        "title": "数字华容道 / 15-Puzzle",
        "menu_play": "p) 开始游戏",
        "menu_help": "h) 帮助",
        "menu_scores": "l) 排行榜",
        "menu_settings": "s) 设置",
        "menu_quit": "q) 退出",
        "menu_choice": "请选择 > ",
        "bye": "再见!",
        "unknown": "未知选项: {choice}",
        "help_title": "帮助",
        "help_body": (
            "目标: 把数字按顺序排列, 1, 2, 3, ..., 空格在右下角。\n"
            "操作: 把空格旁边的数字滑入空格。\n"
            "方向以 “数字滑动方向” 为准 (空格朝相反方向移动):\n"
            "  w / u  上滑   s / d  下滑\n"
            "  a / l  左滑   d / r  右滑   (推荐 w/a/s/d)\n"
            "命令: u=悔棋  h=提示  r=重新洗牌  q=放弃\n"
        ),
        "press_enter": "按回车继续...",
        "settings_title": "设置",
        "settings_lang": "1) 语言: {value}",
        "settings_sound": "2) 声音: {value}",
        "settings_volume": "3) 音量: {value}",
        "settings_size": "4) 棋盘: {value}x{value}",
        "settings_back": "b) 返回",
        "scores_title": "排行榜 (Top 10)",
        "scores_empty": "暂无成绩",
        "scores_row": "{rank:>2}. {name:<12} {score:>5}  ({size}x{size}, {moves}步)",
        "name_prompt": "姓名(空= 不保存): ",
        "moves": "步数: {moves}",
        "input_move": "操作 > ",
        "bad_format": "格式不正确, 请用 w/a/s/d 或 u/d/l/r",
        "illegal": "无法朝该方向滑动",
        "nothing_undo": "无可悔棋",
        "reset_done": "已重新洗牌",
        "hint_label": "提示: {move}",
        "no_hint": "未找到提示",
        "solved": "完成! 共 {moves} 步",
        "score_label": "得分: {score}",
        "ai_played": "",
        "result_solved": "完成",
        "result_quit": "放弃",
        "size_value": "{size}x{size}",
        "lang_zh": "中文",
        "lang_en": "英文",
        "on": "开",
        "off": "关",
        "dir_u": "上",
        "dir_d": "下",
        "dir_l": "左",
        "dir_r": "右",
    },
    "en": {
        "title": "15-Puzzle (Sliding Puzzle)",
        "menu_play": "p) Play",
        "menu_help": "h) Help",
        "menu_scores": "l) Leaderboard",
        "menu_settings": "s) Settings",
        "menu_quit": "q) Quit",
        "menu_choice": "Choose > ",
        "bye": "Bye!",
        "unknown": "Unknown option: {choice}",
        "help_title": "Help",
        "help_body": (
            "Goal: arrange tiles 1, 2, 3, ..., with the blank in the bottom-right.\n"
            "Slide an adjacent tile into the blank.\n"
            "Direction is the TILE's slide direction (the blank moves opposite):\n"
            "  w / u   slide up    s / d   slide down\n"
            "  a / l   slide left  d / r   slide right   (w/a/s/d recommended)\n"
            "Commands: u=undo  h=hint  r=reshuffle  q=quit\n"
        ),
        "press_enter": "Press Enter to continue...",
        "settings_title": "Settings",
        "settings_lang": "1) Language: {value}",
        "settings_sound": "2) Sound: {value}",
        "settings_volume": "3) Volume: {value}",
        "settings_size": "4) Board: {value}x{value}",
        "settings_back": "b) Back",
        "scores_title": "Leaderboard (Top 10)",
        "scores_empty": "No scores yet",
        "scores_row": "{rank:>2}. {name:<12} {score:>5}  ({size}x{size}, {moves} moves)",
        "name_prompt": "Name (empty = skip save): ",
        "moves": "Moves: {moves}",
        "input_move": "Move > ",
        "bad_format": "Bad input. Use w/a/s/d or u/d/l/r",
        "illegal": "Can't slide that direction",
        "nothing_undo": "Nothing to undo",
        "reset_done": "Reshuffled",
        "hint_label": "Hint: {move}",
        "no_hint": "No hint available",
        "solved": "Solved in {moves} moves!",
        "score_label": "Score: {score}",
        "ai_played": "",
        "result_solved": "solved",
        "result_quit": "quit",
        "size_value": "{size}x{size}",
        "lang_zh": "Chinese",
        "lang_en": "English",
        "on": "on",
        "off": "off",
        "dir_u": "up",
        "dir_d": "down",
        "dir_l": "left",
        "dir_r": "right",
    },
}


def t(lang: str, key: str, **kwargs) -> str:
    table = STRINGS.get(lang) or STRINGS["en"]
    s = table.get(key)
    if s is None:
        s = STRINGS["en"].get(key, key)
    if kwargs:
        try:
            return s.format(**kwargs)
        except Exception:
            return s
    return s
