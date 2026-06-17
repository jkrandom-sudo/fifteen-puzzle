"""15-puzzle — main menu and round loop."""
import random
import sys
from typing import Optional

import score as score_mod
import settings as settings_mod
import solver as solver_mod
from board import Board, IllegalMove
from i18n import t
from sound import Sound


class QuitGame(Exception):
    pass


# Human-friendly direction tokens → internal direction codes ('u'/'d'/'l'/'r').
# Note: 'd' is ambiguous (down vs the duplicate of "down"). We treat:
#   w = up         (slide a tile UP)
#   s = down
#   a = left
#   d = right     (when entered standalone; matches WASD)
# Plus single-letter aliases u/d/l/r where 'd' here means DOWN, not RIGHT — we
# disambiguate by checking "wasd" first in parse_move.
DIRECTION_ALIASES = {
    "w": "u",
    "s": "d",
    "a": "l",
    # d handled specially below
    "u": "u",
    "down": "d",
    "up": "u",
    "left": "l",
    "right": "r",
    "l": "l",
    "r": "r",
}


def parse_move(text: str) -> Optional[str]:
    """Parse a movement command. Returns 'u'/'d'/'l'/'r' or None."""
    if not text:
        return None
    tok = text.strip().lower()
    if not tok:
        return None
    # Handle single 'd': prefer 'right' (wasd) since 'r' covers right too.
    # In wasd convention d = right; in udlr convention d = down. We pick wasd.
    if tok == "d":
        return "r"
    return DIRECTION_ALIASES.get(tok)


def render(board: Board, lang: str) -> str:
    return board.render_text()


def play_round(s: dict, sound: Sound, input_func, output, rng=None) -> Optional[dict]:
    if rng is None:
        rng = random.Random()
    lang = s.get("lang", "zh")
    size = int(s.get("size", 4))
    board = Board(size=size, rng=rng)
    # Walk length scales with board size — keep 3x3 fast, 5x5 challenging.
    walk = {3: 60, 4: 200, 5: 400}.get(size, 200)
    board.shuffle(walk=walk)

    def write(msg=""):
        output.write(msg + "\n")

    while True:
        write(render(board, lang))
        write(t(lang, "moves", moves=board.moves))

        if board.is_solved():
            write(t(lang, "solved", moves=board.moves))
            sound.win()
            score = score_mod.compute_score(size, board.moves)
            write(t(lang, "score_label", score=score))
            return {
                "result": "solved",
                "size": size,
                "moves": board.moves,
                "score": score,
            }

        try:
            line = input_func(t(lang, "input_move"))
        except EOFError:
            raise QuitGame()
        cmd = line.strip().lower()
        if cmd == "q":
            return None
        if cmd == "u":
            # 'u' is ambiguous — treat as undo when there's history, else as up-slide.
            if board.history:
                board.undo()
                continue
            # else fall through to direction parse (u = slide up)
        if cmd == "r":
            board.shuffle(walk=walk)
            write(t(lang, "reset_done"))
            continue
        if cmd == "h":
            mv = solver_mod.hint(board.grid)
            if mv is None:
                write(t(lang, "no_hint"))
            else:
                write(t(lang, "hint_label", move=t(lang, f"dir_{mv}")))
            continue
        d = parse_move(cmd)
        if d is None:
            write(t(lang, "bad_format"))
            continue
        try:
            board.play(d)
        except IllegalMove:
            write(t(lang, "illegal"))
            sound.illegal()
            continue
        sound.slide()


def show_help(s: dict, input_func, output) -> None:
    lang = s.get("lang", "zh")
    output.write("\n=== " + t(lang, "help_title") + " ===\n")
    output.write(t(lang, "help_body") + "\n")
    try:
        input_func(t(lang, "press_enter"))
    except EOFError:
        pass


def show_scores(s: dict, input_func, output) -> None:
    lang = s.get("lang", "zh")
    scores = score_mod.load()
    output.write("\n=== " + t(lang, "scores_title") + " ===\n")
    if not scores:
        output.write(t(lang, "scores_empty") + "\n")
    else:
        for i, e in enumerate(scores, 1):
            output.write(t(
                lang, "scores_row",
                rank=i, name=e.get("name", "")[:12],
                score=e.get("score", 0),
                size=e.get("size", 4),
                moves=e.get("moves", 0),
            ) + "\n")
    try:
        input_func(t(lang, "press_enter"))
    except EOFError:
        pass


def settings_menu(s: dict, input_func, output) -> dict:
    while True:
        lang = s.get("lang", "zh")
        output.write("\n=== " + t(lang, "settings_title") + " ===\n")
        output.write(t(lang, "settings_lang", value=t(lang, f"lang_{lang}")) + "\n")
        output.write(t(lang, "settings_sound",
                       value=t(lang, "on" if s.get("sound") else "off")) + "\n")
        output.write(t(lang, "settings_volume", value=s.get("volume", 1)) + "\n")
        output.write(t(lang, "settings_size", value=s.get("size", 4)) + "\n")
        output.write(t(lang, "settings_back") + "\n")
        try:
            choice = input_func(t(lang, "menu_choice")).strip().lower()
        except EOFError:
            break
        if choice == "1":
            settings_mod.cycle_lang(s)
        elif choice == "2":
            settings_mod.toggle_sound(s)
        elif choice == "3":
            settings_mod.cycle_volume(s)
        elif choice == "4":
            settings_mod.cycle_size(s)
        elif choice == "b":
            break
        else:
            output.write(t(lang, "unknown", choice=choice) + "\n")
    settings_mod.save(s)
    return s


def main_menu(input_func=None, output=None, rng=None) -> None:
    if input_func is None:
        input_func = input
    if output is None:
        output = sys.stdout
    if rng is None:
        rng = random.Random()
    s = settings_mod.load()
    settings_mod.save(s)
    while True:
        lang = s.get("lang", "zh")
        output.write("\n=== " + t(lang, "title") + " ===\n")
        output.write(t(lang, "menu_play") + "\n")
        output.write(t(lang, "menu_help") + "\n")
        output.write(t(lang, "menu_scores") + "\n")
        output.write(t(lang, "menu_settings") + "\n")
        output.write(t(lang, "menu_quit") + "\n")
        try:
            choice = input_func(t(lang, "menu_choice")).strip().lower()
        except EOFError:
            output.write(t(lang, "bye") + "\n")
            return
        if choice == "q":
            output.write(t(lang, "bye") + "\n")
            return
        if choice == "p":
            sound = Sound(enabled=bool(s.get("sound", True)),
                          volume=int(s.get("volume", 1)),
                          output=output)
            try:
                result = play_round(s, sound, input_func, output, rng=rng)
            except QuitGame:
                output.write(t(lang, "bye") + "\n")
                return
            if result is None:
                continue
            try:
                name = input_func(t(lang, "name_prompt")).strip()
            except EOFError:
                name = ""
            if name:
                score_mod.add(name, result["score"], result["size"], result["moves"])
        elif choice == "h":
            show_help(s, input_func, output)
        elif choice == "l":
            show_scores(s, input_func, output)
        elif choice == "s":
            settings_menu(s, input_func, output)
        else:
            output.write(t(lang, "unknown", choice=choice) + "\n")


if __name__ == "__main__":
    try:
        main_menu()
    except KeyboardInterrupt:
        print()
