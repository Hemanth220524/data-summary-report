import gradio as gr
from report import generate_summary, generate_bar_chart, generate_pie_chart, export_excel
from database import init_db, save_report, get_history
from auth import init_auth_db, register_user, login_user

init_db()
init_auth_db()

stored_data = {}
current_user = {"username": None, "email": None}


# ---------------- AUTH ---------------- #

def register(username, email, password):
    return register_user(username, email, password)


def login(username, password):
    user = login_user(username, password)

    if user:
        current_user["username"] = user[0]
        current_user["email"] = user[1]

        welcome_message = f"""
        ### Welcome {user[0]} 👋  
        📧 Email: {user[1]}
        """

        return (
            gr.update(visible=False),
            gr.update(visible=True),
            welcome_message,
            ""
        )

    return None, None, "", "Invalid Credentials"


def logout():
    current_user["username"] = None
    current_user["email"] = None

    return (
        gr.update(visible=True),
        gr.update(visible=False),
        "",
        ""
    )


# ---------------- REPORT ---------------- #

def process_file(file):
    if not current_user["username"]:
        return None, "Please Login First", None, None, None, None, None

    df, rows, cols, missing, stats, top5, corr, columns = generate_summary(file)

    save_report(current_user["username"], file.name, rows, cols)

    stored_data["df"] = df
    stored_data["stats"] = stats
    stored_data["corr"] = corr

    return (
        df.head(),
        f"Rows: {rows} | Columns: {cols}",
        missing,
        stats,
        top5,
        corr,
        gr.update(choices=columns, value=columns[0])
    )


def create_charts(column):
    if "df" not in stored_data:
        return None, None

    df = stored_data["df"]
    return generate_bar_chart(df, column), generate_pie_chart(df, column)


def download_excel():
    return export_excel(stored_data["df"],
                        stored_data["stats"],
                        stored_data["corr"])


def view_history():
    return get_history(current_user["username"])


# ---------------- UI ---------------- #

with gr.Blocks() as demo:

    # LOGIN PAGE
    with gr.Column(visible=True) as login_page:
        gr.Markdown("## 🔐 Login / Register")

        username = gr.Textbox(label="Username")
        email = gr.Textbox(label="Email (For Registration)")
        password = gr.Textbox(label="Password", type="password")

        login_btn = gr.Button("Login")
        register_btn = gr.Button("Register")

        auth_message = gr.Textbox(label="Status")

    # DASHBOARD
    with gr.Column(visible=False) as dashboard:

        welcome_text = gr.Markdown()

        logout_btn = gr.Button("Logout")

        with gr.Tab("Upload & Analyze"):

            file_input = gr.File()
            analyze_btn = gr.Button("Generate Report")

            preview = gr.Dataframe()
            info = gr.Textbox()
            missing = gr.Dataframe()
            stats = gr.Dataframe()
            top5 = gr.Dataframe()
            corr = gr.Dataframe()

            column_dropdown = gr.Dropdown(choices=[], label="Select Column")
            bar_chart = gr.Image(label="Bar Chart")
            pie_chart = gr.Image(label="Pie Chart")

            analyze_btn.click(
                process_file,
                inputs=file_input,
                outputs=[
                    preview, info, missing, stats,
                    top5, corr, column_dropdown
                ]
            )

            column_dropdown.change(
                create_charts,
                inputs=column_dropdown,
                outputs=[bar_chart, pie_chart]
            )

        with gr.Tab("Report History"):
            history_btn = gr.Button("Refresh")
            history_table = gr.Dataframe()

            history_btn.click(view_history, outputs=history_table)

    # AUTH EVENTS
    register_btn.click(
        register,
        inputs=[username, email, password],
        outputs=auth_message
    )

    login_btn.click(
        login,
        inputs=[username, password],
        outputs=[login_page, dashboard, welcome_text, auth_message]
    )

    logout_btn.click(
        logout,
        outputs=[login_page, dashboard, welcome_text, auth_message]
    )

demo.launch()