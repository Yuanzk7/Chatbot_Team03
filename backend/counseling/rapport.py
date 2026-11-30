"""라포 형성 컨트롤러: 질문 데이터, 선별, 진행 상태 갱신, 다음 행동 선택.
모델 호출 없이 동작하며, 모델이 보고한 질문 id로 상태를 갱신한다 (본문과의 일치는 테스트에서 확인)."""
import random
from copy import deepcopy
from typing import List, Literal, Optional

from counseling.cards import DECK_BY_ID, deck_text

Category = Literal["daily", "taste", "relationship", "values", "unist"]
Tag = Literal["interest", "values", "workstyle", "relationship", "stability", "academic", "future", "daily"]

CATEGORY_LABELS = {"daily": "일상", "taste": "취향", "relationship": "관계", "values": "가치관", "unist": "학교생활"}
TAG_LABELS = {
    "interest": "흥미·몰입", "values": "가치관·우선순위", "workstyle": "일하는 방식·성향",
    "relationship": "관계·협업", "stability": "안정·도전", "academic": "학업·전공",
    "future": "미래상·목표", "daily": "일상·스트레스",
}

MAX_QUESTIONS = 5       # 상한이지 필수 수량이 아니다
MAX_ASKS = 2            # 같은 질문을 이 횟수까지 물었는데 답이 없으면 건너뛴 것으로 본다
MAX_HOLDS = 2           # 사용자가 다른 이야기를 꺼내 같은 질문을 이 횟수만큼 보류하면 건너뛴 것으로 본다
TURN_LIMIT = 6          # 이 턴까지 알아가기가 안 끝났으면 마무리한다. 대화 자체로 라포가 충분히 쌓였다고 본다
DEFAULT_OPENER_ID = 17  # 범주·태그를 판정할 정보가 부족할 때 시작하는 가벼운 질문

# 분위기를 푸는 가벼운 질문. 진로 맥락 한가운데 끼면 튀므로 다른 후보가 없을 때만 뽑는다
LIGHT_IDS = {1, 3, 7, 13, 14, 15, 44}


def _q(i, category, tags, text):
    return {"id": i, "category": category, "tags": tags, "text": text, "light": i in LIGHT_IDS}

# 모델이 질문을 빠뜨리거나 응답이 차단되면 코드가 원문을 그대로 붙이므로 존댓말로 적는다.
QUESTIONS = [
    _q(1, "daily", ["daily", "workstyle"], "아침형 인간이신가요, 밤형 인간이신가요?"),
    _q(2, "daily", ["daily", "interest"], "혼자 있을 때는 주로 무엇을 하며 시간을 보내시나요?"),
    _q(3, "daily", ["daily"], "하루 중에 가장 좋아하는 시간은 언제인가요?"),
    _q(4, "daily", ["daily", "interest"], "아무 일정 없는 휴일에는 보통 무엇을 하시나요?"),
    _q(5, "daily", ["workstyle"], "계획을 세워서 움직이는 편이신가요, 즉흥적인 편이신가요?"),
    _q(6, "daily", ["daily", "values"], "요즘 일상에서 가장 소소하게 행복한 순간은 언제인가요?"),
    _q(7, "daily", ["daily"], "요즘 가장 자주 먹는 음식이나 좋아하는 음식은 무엇인가요?"),
    _q(8, "daily", ["daily"], "스트레스를 받을 때는 주로 어떻게 푸시나요?"),
    _q(9, "daily", ["daily", "workstyle"], "최근에 새로 생긴 습관이나 바꾸고 싶은 습관이 있으신가요?"),
    _q(10, "daily", ["daily", "interest"], "요즘 가장 기다려지는 일은 무엇인가요?"),
    _q(11, "taste", ["interest"], "요즘 가장 재미있게 하고 있는 것은 무엇인가요?"),
    _q(12, "taste", ["interest", "future"], "시간과 돈이 충분하다면 꼭 해보고 싶은 취미가 있으신가요?"),
    _q(13, "taste", ["interest"], "좋아하는 영화나 드라마 장르는 무엇인가요?"),
    _q(14, "taste", ["interest"], "요즘 가장 자주 듣는 노래나 좋아하는 가수는 누구인가요?"),
    _q(15, "taste", ["interest"], "여행을 간다면 가장 가보고 싶은 곳은 어디인가요?"),
    _q(16, "taste", ["stability", "workstyle"], "여행에서는 새로운 경험을 하는 것과 편하게 쉬는 것 중 어느 쪽이 더 좋으신가요?"),
    _q(17, "taste", ["interest"], "지금까지 해본 것 중에 가장 재미있었던 경험은 무엇인가요?"),
    _q(18, "taste", ["values", "interest"], "남들은 좋아하는데 본인은 별로 좋아하지 않는 것이 있으신가요?"),
    _q(19, "taste", ["interest", "values"], "반대로 남들은 별로 관심 없는데 본인은 유독 좋아하는 것이 있으신가요?"),
    _q(20, "taste", ["interest"], "어릴 때부터 지금까지 꾸준히 좋아하는 것이 있으신가요?"),
    _q(21, "relationship", ["relationship"], "처음 보는 사람과 금방 친해지는 편이신가요?"),
    _q(22, "relationship", ["relationship"], "친한 친구들과 있을 때는 어떤 모습이신가요?"),
    _q(23, "relationship", ["relationship", "values"], "친구를 사귈 때 가장 중요하게 생각하는 것은 무엇인가요?"),
    _q(24, "relationship", ["relationship", "workstyle"], "어떤 성격의 사람과 가장 잘 맞는 것 같으신가요?"),
    _q(25, "relationship", ["relationship", "values"], "반대로 어떤 행동을 하는 사람과는 잘 맞지 않으신가요?"),
    _q(26, "relationship", ["relationship", "workstyle"], "고민이 생기면 주변 사람에게 이야기하는 편이신가요, 혼자 해결하는 편이신가요?"),
    _q(27, "relationship", ["relationship", "daily"], "기분이 좋지 않을 때는 혼자 있는 것과 누군가 옆에 있어 주는 것 중 어느 쪽이 좋으신가요?"),
    _q(28, "relationship", ["relationship"], "친구나 주변 사람에게 가장 고마웠던 순간은 언제인가요?"),
    _q(29, "relationship", ["relationship"], "사람들이 처음 봤을 때와 친해진 후에 다르다고 말하는 점이 있으신가요?"),
    _q(30, "relationship", ["values", "future"], "주변 사람들에게 어떤 사람으로 기억되고 싶으신가요?"),
    _q(31, "values", ["values"], "요즘 가장 중요하게 여기는 것은 무엇인가요?"),
    _q(32, "values", ["values", "daily"], "어떤 순간에 '오늘 하루 잘 보냈다'는 생각이 드시나요?"),
    _q(33, "values", ["values"], "돈, 시간, 인간관계 중에 지금 가장 중요하게 생각하는 것은 무엇인가요?"),
    _q(34, "values", ["stability", "values"], "무언가를 선택할 때 안정적인 것과 새로운 도전 중 어느 쪽에 더 끌리시나요?"),
    _q(35, "values", ["values", "future"], "지금까지 살면서 가장 잘했다고 생각하는 선택은 무엇인가요?"),
    _q(36, "values", ["future", "interest"], "살면서 꼭 한 번은 해보고 싶은 일이 있으신가요?"),
    _q(37, "values", ["values", "future"], "어떤 사람을 보면 멋있거나 존경스럽다고 느끼시나요?"),
    _q(38, "values", ["values", "future"], "생각하시는 행복한 삶은 어떤 모습인가요?"),
    _q(39, "values", ["future"], "5년 뒤에는 어떤 일상을 보내고 계시면 좋을까요?"),
    _q(40, "values", ["values"], "지금 가장 소중하고 잃고 싶지 않은 것은 무엇인가요?"),
    _q(41, "unist", ["academic", "values"], "UNIST에 오기로 결정한 가장 큰 이유는 무엇인가요?"),
    _q(42, "unist", ["academic", "daily"], "UNIST에 와서 가장 좋았던 점은 무엇인가요?"),
    _q(43, "unist", ["academic", "daily"], "반대로 UNIST 생활에서 가장 아쉽거나 힘든 점은 무엇인가요?"),
    _q(44, "unist", ["daily"], "학교에서 가장 좋아하는 장소는 어디인가요?"),
    _q(45, "unist", ["academic", "interest"], "지금까지 들은 수업 중에 가장 재미있었던 수업은 무엇인가요?"),
    _q(46, "unist", ["academic", "interest"], "전공 공부를 하면서 의외로 재미있다고 느낀 분야가 있으신가요?"),
    _q(47, "unist", ["interest", "relationship"], "학교에서 공부 말고 가장 재미있게 했던 활동은 무엇인가요?"),
    _q(48, "unist", ["future", "interest"], "대학생활이 끝나기 전에 꼭 해보고 싶은 것이 있으신가요?"),
    _q(49, "unist", ["future"], "졸업 후에는 어떤 일을 하면서 살고 싶으신가요?"),
    _q(50, "unist", ["academic", "values"], "UNIST에 들어오기 전과 지금을 비교하면 가장 많이 달라진 점은 무엇인가요?"),
]
QUESTIONS_BY_ID = {q["id"]: q for q in QUESTIONS}

Status = Literal["pending", "asked", "answered", "skipped"]


def empty_rapport():
    return {
        "category": None,       # 모델이 판정한 범주 (내부 분류)
        "tags": [],             # 고민에서 드러난 주제 태그
        "questions": [],        # {id, text, status, asks}
        "done": False,
        "end_reason": None,     # completed | turn_limit | user_requested(상담 재촉으로 일찍 마무리)
        "done_turn": None,      # done으로 바뀐 턴 (그 턴에만 마무리 지시를 넣는다)
        "cards": None,          # 챗봇이 정한 라포 카드 {offered, source, chosen_id, dismissed, turn} (cards.py)
        "last_follow_up_turn": None,  # 사용자 이야기에 후속 질문을 한 턴. 연속 두 턴은 하지 않는다
        "start_turn": 0,        # 이번 알아가기가 시작된 턴. 다시 할 때 턴 제한을 여기서부터 센다
        "past_ids": [],         # 이전 알아가기에서 이미 물은 질문 id. 다시 할 때 제외한다
        "previous_card": None,  # 다시 하기 전에 확인한 카드. 새 카드를 확인하기 전까지 화면에 보여준다
    }


def _entry(q):
    return {"id": q["id"], "text": q["text"], "status": "pending", "asks": 0, "holds": 0}


def select_questions(category, tags, exclude_ids, limit, rng=random):
    """범주 일치 1점 + 태그 겹침 1점씩, 가벼운 질문은 1점 감점. 0점 이하는 제외. 동점은 무작위. 최대 limit개."""
    scored = []
    for q in QUESTIONS:
        if q["id"] in exclude_ids:
            continue
        score = (1 if category and q["category"] == category else 0) + len(set(q["tags"]) & set(tags))
        if q["light"]:
            score -= 1
        if score > 0:
            scored.append((score, rng.random(), q))
    scored.sort(key=lambda t: (-t[0], t[1]))
    return [q for _, _, q in scored[:limit]]


def current_question(rapport):
    return next((q for q in rapport["questions"] if q["status"] == "asked"), None)


# 진로 상담 중에 알아가기를 다시 시작한다. 이전 범주·태그는 이어 쓰고, 이미 물은 질문은 빼고 새 질문을 고른다.
def restart(rapport, turn, rng=random):
    past = set(rapport.get("past_ids", [])) | {q["id"] for q in rapport["questions"]}
    cards = rapport.get("cards")
    chosen = next((c for c in cards["offered"] if c["id"] == cards.get("chosen_id")), None) if cards else None
    r = empty_rapport()
    r.update(category=rapport["category"], tags=list(rapport["tags"]), start_turn=turn, past_ids=sorted(past),
             previous_card=chosen or rapport.get("previous_card"))
    picked = select_questions(r["category"], r["tags"], past, MAX_QUESTIONS, rng)
    if not picked:
        pool = [q for q in QUESTIONS if q["id"] not in past and not q["light"]]
        picked = rng.sample(pool, min(MAX_QUESTIONS, len(pool)))
    r["questions"] = [_entry(q) for q in picked]
    return r


# 첫 인사에 붙여 묻는 기본 질문을 이미 물은 질문으로 넣는다. 알아가기는 동의 단계 없이 바로 시작한다.
def open_with_default(rapport):
    q = _entry(QUESTIONS_BY_ID[DEFAULT_OPENER_ID])
    q.update(status="asked", asks=1)
    rapport["questions"].append(q)


def _finish(rapport, reason, turn):
    rapport["done"] = True
    rapport["end_reason"] = reason
    rapport["done_turn"] = turn


# 라포 질문의 답변·개별 건너뛰기·완료를 반영한다. 상담을 재촉하면 남은 질문을 줄여 카드 단계로 넘긴다.
def apply_classification(rapport, signals, turn, rng=random):
    """분류 호출 결과(signals: rapport_category, concern_tags, rapport_answered_ids, rapport_skipped,
    wants_concern_first)를 반영한다. 모델이 보고한 id는 이 상담에서 뽑힌 질문에 속할 때만 쓴다."""
    r = deepcopy(rapport)
    if r["done"]:
        return r

    if signals.wants_concern_first:
        # 알아가기를 건너뛰지는 않는다. 남은 질문만 줄이고 이번 턴에 마무리해 카드를 보여준다.
        _finish(r, "user_requested", turn)
        return r
    if turn - r.get("start_turn", 0) >= TURN_LIMIT:
        # 사용자가 자기 이야기를 계속 꺼내 질문이 보류되더라도, 이 시점이면 마무리하고 카드를 보여준다
        _finish(r, "turn_limit", turn)
        return r

    if r["category"] is None and signals.rapport_category:
        r["category"] = signals.rapport_category
    for t in signals.concern_tags:
        if t not in r["tags"]:
            r["tags"].append(t)

    # 질문 선별: 정보가 생기면 최대 5개까지 채우고, 정보가 없으면 가벼운 질문 하나로 시작
    have = {q["id"] for q in r["questions"]} | set(r.get("past_ids", []))
    if len(r["questions"]) < MAX_QUESTIONS and (r["category"] or r["tags"]):
        for q in select_questions(r["category"], r["tags"], have, MAX_QUESTIONS - len(r["questions"]), rng):
            r["questions"].append(_entry(q))
    elif not r["questions"]:
        r["questions"].append(_entry(QUESTIONS_BY_ID[DEFAULT_OPENER_ID]))

    by_id = {q["id"]: q for q in r["questions"]}
    for qid in signals.rapport_answered_ids:
        q = by_id.get(qid)
        if q and q["status"] in ("pending", "asked"):
            q["status"] = "answered"
    cur = current_question(r)
    if signals.rapport_skipped and cur:  # 건너뛰기는 현재 질문에만 적용
        cur["status"] = "skipped"
        # 정보가 없어 더 고를 질문이 없을 때 건너뛰기만으로 알아가기가 끝나지 않도록 가볍지 않은 질문 하나를 더 고른다.
        if len(r["questions"]) < MAX_QUESTIONS and all(q["status"] == "skipped" for q in r["questions"]):
            used = have | {q["id"] for q in r["questions"]}
            pool = [q for q in QUESTIONS if q["id"] not in used and not q["light"]]
            if pool:
                r["questions"].append(_entry(rng.choice(pool)))

    if r["questions"] and all(q["status"] in ("answered", "skipped") for q in r["questions"]):
        _finish(r, "completed", turn)
    return r


def _skip_current_and_check(r, cur, turn):
    """현재 질문을 건너뛴 것으로 처리하고, 전부 끝났으면 completed로 마친다. 마쳤으면 True."""
    cur["status"] = "skipped"
    if all(q["status"] in ("answered", "skipped") for q in r["questions"]):
        _finish(r, "completed", turn)
        return True
    return False


def choose_action(rapport, turn, hold=False):
    """응답 생성 전에 다음 행동을 고른다. 답이 없는 현재 질문을 먼저 처리하고, 너무 여러 번 물은 질문은 건너뛴다.
    hold=True면 이번 턴에는 다른 질문(해석 확인·사용자 발언 후속)을 하므로 라포 질문을 보류한다.
    돌려주는 action: {"type": "ask"|"continue"|"hold"|"wrap_up"|"none", "question": {...}|None}"""
    r = rapport
    if r["done"]:
        if r["done_turn"] == turn:
            return {"type": "wrap_up", "question": None}
        return {"type": "none", "question": None}

    cur = current_question(r)
    if hold:
        # 보류가 거듭되면 사용자의 흐름을 따라가고 그 질문은 놓아준다
        if cur:
            cur["holds"] = cur.get("holds", 0) + 1
            if cur["holds"] >= MAX_HOLDS and _skip_current_and_check(r, cur, turn):
                return {"type": "wrap_up", "question": None}
        return {"type": "hold", "question": None}

    if cur and cur["asks"] >= MAX_ASKS:
        if _skip_current_and_check(r, cur, turn):
            return {"type": "wrap_up", "question": None}
        cur = None
    if cur:
        return {"type": "continue", "question": cur}
    nxt = next((q for q in r["questions"] if q["status"] == "pending"), None)
    if nxt:
        return {"type": "ask", "question": nxt}
    return {"type": "none", "question": None}


def apply_reply(rapport, action, asked_question_id):
    """모델이 실제로 물었다고 보고한 경우에만 asked로 바꾼다. 지시한 질문 id 외의 값, 보류 턴의 보고는 무시한다."""
    q = action.get("question")
    if action["type"] in ("ask", "continue") and q and asked_question_id == q["id"]:
        q["status"] = "asked"
        q["asks"] += 1


def progress(rapport):
    qs = rapport["questions"]
    return {
        "answered": sum(q["status"] == "answered" for q in qs),
        "skipped": sum(q["status"] == "skipped" for q in qs),
        "remaining": sum(q["status"] in ("pending", "asked") for q in qs),
        "total": len(qs),
    }


# 실제로 진행 중인 라포 질문이나 카드 제시에 필요한 지시만 전달한다. 완료 후에는 생략한다.
def format_rapport(rapport, action):
    t = action["type"]
    if t in ("none", "hold"):
        return ""
    lines = ["## 서로 알아가기"]
    q = action.get("question")
    if t in ("ask", "continue"):
        lines.append(f"지정 질문 (id {q['id']}): {q['text']}")
        if t == "continue":
            lines.append("아직 답하지 않은 질문이다. 같은 문장을 반복하지 말고 답할 기회나 건너뛰기를 안내한다.")
        lines.append(f"지정 질문을 말투에 맞게 바꾸어 question에만 쓰고 asked_question_id={q['id']}로 둔다. 별도 답변이 없으면 content는 빈 문자열이다.")
    elif t == "wrap_up":
        lines.append("알아가기 단계가 끝났다. 경험과 기준을 짧게 되짚고, 대화를 보고 고른 카드 한 장을 아래에 보여준다고 안내한다. 카드 이름과 설명은 화면에 따로 표시되므로 content에 쓰지 않는다.")
        if rapport["end_reason"] == "user_requested":
            lines.append("사용자가 진로 상담을 원해 남은 알아가기 질문을 줄였다. 진로 조언은 아직 하지 않고, 카드를 확인하면 바로 진로 상담으로 이어간다고 안내한다.")
        lines.append("rapport_cards에는 대화와 가장 가까운 카드 1장을 반드시 고른다. 근거가 되는 사용자 발언이 있으면 evidence에 짧게 인용하고, 없으면 evidence는 비운다.")
        lines.append(deck_text())
    return "\n".join(lines)
