# --------------------- Trivia API setup --------------------------------------------------
import html
import requests  # type: ignore

score = 0
questions = []  # List of questions
correct_ans = []  # List of answers


# This creates a new list based on user settings
def get_list(x, category, difficulty):
    if category == 1:
        # The URL for 'all categories' is different so this is how I fixed it
        url = f"https://opentdb.com/api.php?amount={x}&difficulty={difficulty}&type=boolean"
    else:
        url = f"https://opentdb.com/api.php?amount={x}&category={category}&difficulty={difficulty}&type=boolean"
    response = requests.get(url)
    data = response.json()
    # Clears the previous list [when user restarts]
    questions.clear()
    correct_ans.clear()
    # This adds questions to list even if requested amount > actual question amount
    if "results" in data and len(data["results"]) > 0:
        for question in data["results"]:
            questions.append(html.unescape(question["question"]))
            correct_ans.append(question["correct_answer"])


# This checks to see if user answer matches correct answer
def check(question_index, answer):
    if answer == correct_ans[question_index]:
        return True  # If correct, the function returns True
    return False  # If incorrect, the function returns False


# --------------------- Styling -----------------------------------------------------------
CUSTOM_CSS = """
body {
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 1.5rem;
    background: radial-gradient(circle at top, #1e293b 0%, #0f172a 70%);
}
.trivia-card {
    width: 100%;
    max-width: 620px;
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 16px;
    padding: 2rem;
    box-shadow: 0 20px 45px rgba(0, 0, 0, 0.35);
}
.hero-header {
    display: flex;
    align-items: center;
    gap: 1.25rem;
    margin-bottom: 1.25rem;
}
.hero-header img {
    width: 72px;
    height: 72px;
    object-fit: contain;
    border-radius: 12px;
}
.hero-header h1, .card-title {
    margin: 0;
    color: #f8fafc;
}
.subtitle {
    color: #94a3b8;
    margin-bottom: 1.75rem;
    line-height: 1.5;
}
.top-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.75rem;
    font-size: 0.9rem;
    color: #94a3b8;
}
.score-pill {
    background: #0f172a;
    border: 1px solid #334155;
    color: #38bdf8;
    padding: 0.25rem 0.75rem;
    border-radius: 999px;
    font-weight: 600;
}
.progress-track {
    width: 100%;
    height: 8px;
    background: #0f172a;
    border-radius: 999px;
    overflow: hidden;
    margin-bottom: 1.75rem;
}
.progress-fill {
    height: 100%;
    background: linear-gradient(90deg, #38bdf8, #818cf8);
    border-radius: 999px;
    transition: width 0.3s ease;
}
.question-text {
    font-size: 1.3rem;
    font-weight: 600;
    color: #f8fafc;
    line-height: 1.45;
    margin-bottom: 1.75rem;
}
.tf-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 1rem;
}
.btn-true {
    background: #16a34a;
    border-color: #16a34a;
    font-weight: 600;
}
.btn-true:hover {
    background: #15803d;
    border-color: #15803d;
}
.btn-false {
    background: #dc2626;
    border-color: #dc2626;
    font-weight: 600;
}
.btn-false:hover {
    background: #b91c1c;
    border-color: #b91c1c;
}
.btn-primary {
    width: 100%;
    background: #38bdf8;
    border-color: #38bdf8;
    color: #0f172a;
    font-weight: 700;
}
.btn-primary:hover {
    background: #0ea5e9;
    border-color: #0ea5e9;
}
.btn-secondary {
    width: 100%;
    background: transparent;
    border-color: #475569;
    color: #e2e8f0;
}
.feedback-banner {
    padding: 1rem 1.25rem;
    border-radius: 12px;
    margin-bottom: 1.25rem;
    font-weight: 600;
    text-align: center;
}
.feedback-correct {
    background: rgba(22, 163, 74, 0.18);
    border: 1px solid #16a34a;
    color: #4ade80;
}
.feedback-incorrect {
    background: rgba(220, 38, 38, 0.18);
    border: 1px solid #dc2626;
    color: #f87171;
}
.final-score {
    font-size: 3rem;
    font-weight: 800;
    color: #38bdf8;
    text-align: center;
    margin: 0.75rem 0 0.25rem;
}
.final-sub {
    text-align: center;
    color: #94a3b8;
    margin-bottom: 1.75rem;
}
.action-row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 0.75rem;
}
"""

# --------------------- All of the FastHTML stuff ----------------------------------------
from fasthtml import common as fh  # type: ignore  # noqa: E402

app, rt = fh.fast_app(
    static_path="public",
    live=False,
    hdrs=(fh.Style(CUSTOM_CSS),),
)


def page(title, *content):
    return fh.Title(title), fh.Main(fh.Div(*content, cls="trivia-card"))


@rt("/")  # Home page
def get():
    global score
    score = 0  # Resets the score to zero every restart
    return page(
        "Trivia Game",
        fh.Div(
            fh.Img(src="question.png", alt="Trivia icon", onerror="this.style.display='none'"),
            fh.H1("Trivia Game"),
            cls="hero-header",
        ),
        fh.P(
            "Here is a Trivia game that I made using API calls and FastHTML. Click start to begin.",
            cls="subtitle",
        ),
        fh.Form(
            fh.Button("Start", type="submit", cls="btn-primary"),
            action="/settings",
            method="get",
        ),
    )


@rt("/settings")  # Settings page for the types of questions
def get():  # noqa: F811
    question_amount = fh.Input(
        name="question_amount", required=True, type="number", min="1", max="50", value="10"
    )
    # These are all the categories (the value corresponds to API URL)
    category_dd = fh.Select(
        fh.Option("All", value="1", selected=True),
        fh.Option("General Knowledge", value="9"),
        fh.Option("Books", value="10"),
        fh.Option("Film", value="11"),
        fh.Option("Music", value="12"),
        fh.Option("Theatre", value="13"),
        fh.Option("Television", value="14"),
        fh.Option("Video Games", value="15"),
        fh.Option("Board Games", value="16"),
        fh.Option("Science and Nature", value="17"),
        fh.Option("Science: Computers", value="18"),
        fh.Option("Science: Mathematics", value="19"),
        fh.Option("Mythology", value="20"),
        fh.Option("Sports", value="21"),
        fh.Option("Geography", value="22"),
        fh.Option("History", value="23"),
        fh.Option("Politics", value="24"),
        fh.Option("Art", value="25"),
        fh.Option("Celebrities", value="26"),
        fh.Option("Animals", value="27"),
        fh.Option("Vehicles", value="28"),
        fh.Option("Comics", value="29"),
        fh.Option("Science: Gadgets", value="30"),
        fh.Option("Japanese Anime", value="31"),
        fh.Option("Cartoons", value="32"),
        name="category_dd",
    )
    # Difficulty dropdown menu
    difficulty_dd = fh.Select(
        fh.Option("Easy", value="easy", selected=True),
        fh.Option("Medium", value="medium"),
        fh.Option("Hard", value="hard"),
        name="difficulty_dd",
    )
    return page(
        "Settings Menu",
        fh.H2("Settings Menu", cls="card-title"),
        fh.P("Pick your category, difficulty, and number of questions.", cls="subtitle"),
        fh.Form(
            fh.Label("Number of Questions:", question_amount),
            fh.Label("Select Category:", category_dd),
            fh.Label("Select Difficulty:", difficulty_dd),
            fh.Button("Start", type="submit", cls="btn-primary"),
            action="/settings",
            method="post",
        ),
    )


@rt("/settings")
# This posts the settings from the settings screen into the get_list function
def post(question_amount: int, category_dd: str, difficulty_dd: str):
    global score
    score = 0
    get_list(question_amount, int(category_dd), difficulty_dd)
    return fh.Redirect("/questions/0")


# Each question has a different page, this is the general page
@rt("/questions/{question_num:int}")
def get(question_num: int):  # noqa: F811
    total = len(questions)

    if total == 0:
        return page(
            "No Questions Found",
            fh.H2("No Questions Available", cls="card-title"),
            fh.P(
                "No questions were returned for that combination. Try a different category or difficulty.",
                cls="subtitle",
            ),
            fh.Form(
                fh.Button("Back to Settings", type="submit", cls="btn-primary"),
                action="/settings",
                method="get",
            ),
        )

    if question_num >= total:  # Repeats questions until list is over
        pct = round((score / total) * 100)
        return page(
            "DONE",
            fh.H2("Quiz Complete", cls="card-title", style="text-align: center;"),
            fh.Div(f"{score} / {total}", cls="final-score"),
            fh.P(f"{pct}% correct", cls="final-sub"),
            fh.Div(
                fh.Form(
                    fh.Button("Play Again", type="submit", cls="btn-primary"),
                    action="/settings",
                    method="get",
                ),
                fh.Form(
                    fh.Button("Return Home", type="submit", cls="btn-secondary"),
                    action="/",
                    method="get",
                ),
                cls="action-row",
            ),
        )

    progress_pct = round(((question_num + 1) / total) * 100)
    inp = fh.Div(
        fh.Form(
            fh.Div(
                fh.Button("True", name="answer", value="True", type="submit", cls="btn-true"),
                fh.Button("False", name="answer", value="False", type="submit", cls="btn-false"),
                cls="tf-grid",
            ),
            hx_post=f"/check/{question_num}",
            hx_target="#answer-area",
            hx_swap="innerHTML",
        ),
        id="answer-area",
    )
    return page(
        f"Question: {question_num + 1}/{total}",
        fh.Div(
            fh.Span(f"Question {question_num + 1} of {total}"),
            fh.Span(f"Score: {score}", cls="score-pill"),
            cls="top-bar",
        ),
        fh.Div(
            fh.Div(cls="progress-fill", style=f"width: {progress_pct}%"),
            cls="progress-track",
        ),
        fh.P(questions[question_num], cls="question-text"),
        inp,
    )


@rt("/check/{question_num:int}")
def post(question_num: int, answer: str):  # noqa: F811
    global score
    is_correct = check(question_num, answer)
    if is_correct:
        score += 1
        banner_cls = "feedback-banner feedback-correct"
        label = "Correct!"
    else:
        banner_cls = "feedback-banner feedback-incorrect"
        label = f"Incorrect — the answer was {correct_ans[question_num]}."

    next_label = "See Results" if question_num + 1 >= len(questions) else "Next Question →"
    return fh.Div(
        fh.Div(label, cls=banner_cls),
        fh.Form(
            fh.Button(next_label, type="submit", cls="btn-primary"),
            action=f"/questions/{question_num + 1}",
            method="get",
        ),
    )


fh.serve()  # Runs the code