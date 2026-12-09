
import os
import tempfile
import gradio as gr
from groq import Groq
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib import colors
from xml.sax.saxutils import escape


# ==========================================
# 1. GROQ API CONFIGURATION
# ==========================================

API_KEY = os.environ.get("GROQ_API_KEY")

MODEL_NAME = "openai/gpt-oss-120b"

client = Groq(api_key=API_KEY) if API_KEY else None


def ask_ai(prompt, system_prompt="You are a helpful AI learning assistant.",
           max_tokens=3000):

    if not client:
        return (
            "ERROR: Groq API key not found. "
            "Please add GROQ_API_KEY in Render Environment Variables."
        )

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=max_tokens
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"An error occurred: {str(e)}"


# ==========================================
# 2. AI LEARNING ROADMAP GENERATOR
# ==========================================

def generate_roadmap(skill, level, duration, daily_time, goal):

    if not skill.strip():
        return "Please enter a skill or subject.", None

    prompt = f"""
Create a detailed and practical learning roadmap.

Skill: {skill}
Current Level: {level}
Learning Duration: {duration}
Daily Study Time: {daily_time}
Learning Goal: {goal}

Include:

1. Learning overview
2. Required prerequisites
3. Week-by-week learning plan
4. Daily learning activities
5. Recommended free learning resources
6. Practical exercises
7. Projects to build
8. Weekly milestones
9. Final assessment
10. Tips for success

Make the roadmap beginner-friendly, realistic and actionable.
Use clear headings, bullet points and tables where useful.
"""

    result = ask_ai(
        prompt,
        "You are an expert learning roadmap designer.",
        max_tokens=4000
    )

    return result, create_pdf(result, f"{skill} Learning Roadmap")


# ==========================================
# 3. PDF EXPORT
# ==========================================

def create_pdf(content, title="AI Learning Roadmap"):

    if content.startswith("ERROR:"):
        return None

    try:
        file = tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".pdf"
        )
        file.close()

        doc = SimpleDocTemplate(
            file.name,
            pagesize=A4,
            rightMargin=45,
            leftMargin=45,
            topMargin=45,
            bottomMargin=45
        )

        styles = getSampleStyleSheet()

        heading_style = ParagraphStyle(
            "CustomHeading",
            parent=styles["Heading1"],
            textColor=colors.darkblue,
            spaceAfter=12
        )

        body_style = ParagraphStyle(
            "CustomBody",
            parent=styles["BodyText"],
            leading=15,
            spaceAfter=8
        )

        story = [
            Paragraph(escape(title), heading_style),
            Spacer(1, 12)
        ]

        for line in content.split("\n"):

            line = line.strip()

            if not line:
                story.append(Spacer(1, 6))
                continue

            if line.startswith("#"):
                clean_line = line.lstrip("#").strip()
                story.append(
                    Paragraph(escape(clean_line), heading_style)
                )

            elif line.startswith(("- ", "* ")):
                clean_line = "• " + line[2:]
                story.append(
                    Paragraph(escape(clean_line), body_style)
                )

            else:
                story.append(
                    Paragraph(escape(line), body_style)
                )

        doc.build(story)

        return file.name

    except Exception:
        return None


# ==========================================
# 4. AI CHAT TUTOR
# ==========================================

def chat_tutor(message, history, skill):

    if not message.strip():
        return history, ""

    history = history or []

    messages = [
        {
            "role": "system",
            "content": (
                f"You are a friendly AI tutor helping the student "
                f"learn {skill or 'different subjects'}. "
                "Explain concepts simply, give examples, "
                "and guide the student step by step."
            )
        }
    ]

    for item in history:
        if isinstance(item, dict) and item.get("role") in ["user", "assistant"]:
            messages.append({
                "role": item["role"],
                "content": item["content"]
            })

    messages.append({
        "role": "user",
        "content": message
    })

    if not client:
        answer = "Please configure your GROQ_API_KEY first."
    else:
        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=messages,
                temperature=0.7,
                max_tokens=1500
            )

            answer = response.choices[0].message.content

        except Exception as e:
            answer = f"Error: {str(e)}"

    history = history + [
        {"role": "user", "content": message},
        {"role": "assistant", "content": answer}
    ]

    return history, ""


# ==========================================
# 5. DAILY LEARNING TASK GENERATOR
# ==========================================

def generate_daily_tasks(skill, level, study_time, goal):

    if not skill.strip():
        return "Please enter a skill."

    prompt = f"""
Create a practical daily learning schedule.

Skill: {skill}
Level: {level}
Available Study Time: {study_time}
Goal: {goal}

Provide a 7-day learning plan.

For each day include:
- Topic to learn
- Practical activity
- Exercise
- Expected outcome

Keep the plan realistic and beginner-friendly.
"""

    return ask_ai(prompt, max_tokens=2500)


# ==========================================
# 6. AI QUIZ GENERATOR
# ==========================================

def generate_ai_quiz(skill, level, num_questions):

    if not skill.strip():
        return "Please enter a skill or subject."

    prompt = f"""
Create a quiz about: {skill}

Student Level: {level}
Number of Questions: {num_questions}

Include:
- Multiple choice questions
- Four options per question
- Correct answer
- Short explanation for each answer

Put the answer key at the end.
Make the questions appropriate for the student's level.
"""

    return ask_ai(prompt, max_tokens=2500)


# ==========================================
# 7. AI PROJECT GENERATOR
# ==========================================

def generate_ai_project(skill, level, goal):

    if not skill.strip():
        return "Please enter a skill."

    prompt = f"""
Suggest 3 practical projects for learning: {skill}

Student Level: {level}
Learning Goal: {goal}

For each project provide:
1. Project name
2. Project description
3. Skills required
4. Tools required
5. Step-by-step instructions
6. Expected final result
7. Possible improvements

Make the projects practical and suitable for the student's level.
"""

    return ask_ai(prompt, max_tokens=3000)


# ==========================================
# 8. PROGRESS TRACKER
# ==========================================

TRACKER_TASKS = [
    "Day 1 - Learning started",
    "Day 2 - Studied the basics",
    "Day 3 - Practiced concepts",
    "Day 4 - Completed exercises",
    "Day 5 - Built something small",
    "Day 6 - Reviewed learning",
    "Day 7 - Completed weekly goal"
]


def update_progress(completed):

    completed = completed or []

    total = len(TRACKER_TASKS)
    done = len(completed)
    percentage = int((done / total) * 100)

    result = f"""
## Your Learning Progress

**Completed:** {done} out of {total} tasks

**Progress:** {percentage}%

"""

    if percentage == 100:
        result += "🎉 Congratulations! You completed all weekly tasks!"
    elif percentage >= 50:
        result += "👏 Great work! Keep going."
    else:
        result += "💪 Keep learning. Every small step matters!"

    return result


# ==========================================
# 9. GRADIO USER INTERFACE
# ==========================================

with gr.Blocks(
    theme=gr.themes.Soft(),
    title="AI Learning Roadmap Generator"
) as demo:

    gr.Markdown(
        """
        # 🎓 AI Learning Roadmap Generator

        ### Your personal AI-powered learning assistant

        Generate roadmaps, learn with an AI tutor, practice quizzes,
        build projects and track your progress.
        """
    )

    # TAB 1: ROADMAP

    with gr.Tab("📚 Learning Roadmap"):

        gr.Markdown("## Generate Your Personalized Learning Roadmap")

        with gr.Row():

            skill = gr.Textbox(
                label="What do you want to learn?",
                placeholder="e.g. Python, Web Development, AI"
            )

            level = gr.Dropdown(
                choices=["Beginner", "Intermediate", "Advanced"],
                value="Beginner",
                label="Your Current Level"
            )

        with gr.Row():

            duration = gr.Dropdown(
                choices=[
                    "2 Weeks",
                    "1 Month",
                    "2 Months",
                    "3 Months",
                    "6 Months"
                ],
                value="1 Month",
                label="Learning Duration"
            )

            daily_time = gr.Dropdown(
                choices=[
                    "30 Minutes",
                    "1 Hour",
                    "2 Hours",
                    "3 Hours",
                    "4+ Hours"
                ],
                value="1 Hour",
                label="Daily Study Time"
            )

        goal = gr.Textbox(
            label="Your Learning Goal",
            placeholder="What do you want to achieve?"
        )

        roadmap_button = gr.Button(
            "🚀 Generate My Roadmap",
            variant="primary"
        )

        roadmap_output = gr.Markdown(
            label="Your Learning Roadmap"
        )

        pdf_output = gr.File(
            label="Download Roadmap as PDF"
        )

        roadmap_button.click(
            generate_roadmap,
            inputs=[
                skill,
                level,
                duration,
                daily_time,
                goal
            ],
            outputs=[
                roadmap_output,
                pdf_output
            ]
        )

    # TAB 2: CHAT TUTOR

    with gr.Tab("💬 AI Chat Tutor"):

        gr.Markdown("## Ask Your Personal AI Tutor")

        tutor_skill = gr.Textbox(
            label="What subject are you learning?",
            placeholder="e.g. Python programming"
        )

        chatbot = gr.Chatbot(
            label="AI Tutor",
            type="messages",
            height=400
        )

        chat_message = gr.Textbox(
            label="Ask a question",
            placeholder="Type your question here..."
        )

        chat_button = gr.Button("Send", variant="primary")
        clear_chat = gr.Button("Clear Chat")

        chat_button.click(
            chat_tutor,
            inputs=[
                chat_message,
                chatbot,
                tutor_skill
            ],
            outputs=[
                chatbot,
                chat_message
            ]
        )

        chat_message.submit(
            chat_tutor,
            inputs=[
                chat_message,
                chatbot,
                tutor_skill
            ],
            outputs=[
                chatbot,
                chat_message
            ]
        )

        clear_chat.click(
            lambda: ([], ""),
            outputs=[chatbot, chat_message]
        )

    # TAB 3: DAILY TASKS

    with gr.Tab("📅 Daily Learning Tasks"):

        gr.Markdown("## Generate Your 7-Day Learning Plan")

        daily_skill = gr.Textbox(
            label="Skill",
            placeholder="e.g. Data Science"
        )

        daily_level = gr.Dropdown(
            choices=["Beginner", "Intermediate", "Advanced"],
            value="Beginner",
            label="Level"
        )

        daily_study_time = gr.Dropdown(
            choices=[
                "30 Minutes",
                "1 Hour",
                "2 Hours",
                "3 Hours"
            ],
            value="1 Hour",
            label="Daily Study Time"
        )

        daily_goal = gr.Textbox(
            label="Your Goal",
            placeholder="What do you want to achieve?"
        )

        daily_button = gr.Button(
            "Generate Daily Tasks",
            variant="primary"
        )

        daily_output = gr.Markdown()

        daily_button.click(
            generate_daily_tasks,
            inputs=[
                daily_skill,
                daily_level,
                daily_study_time,
                daily_goal
            ],
            outputs=daily_output
        )

    # TAB 4: QUIZ GENERATOR

    with gr.Tab("🧠 AI Quiz Generator"):

        gr.Markdown("## Test Your Knowledge with AI")

        quiz_skill = gr.Textbox(
            label="Quiz Subject",
            placeholder="e.g. Python basics"
        )

        quiz_level = gr.Dropdown(
            choices=["Beginner", "Intermediate", "Advanced"],
            value="Beginner",
            label="Difficulty Level"
        )

        quiz_questions = gr.Slider(
            minimum=3,
            maximum=15,
            value=5,
            step=1,
            label="Number of Questions"
        )

        quiz_button = gr.Button(
            "Generate Quiz",
            variant="primary"
        )

        quiz_output = gr.Markdown()

        quiz_button.click(
            generate_ai_quiz,
            inputs=[
                quiz_skill,
                quiz_level,
                quiz_questions
            ],
            outputs=quiz_output
        )

    # TAB 5: PROJECT GENERATOR

    with gr.Tab("🛠️ AI Project Generator"):

        gr.Markdown("## Get Practical Project Ideas")

        project_skill = gr.Textbox(
            label="What skill are you learning?",
            placeholder="e.g. Web Development"
        )

        project_level = gr.Dropdown(
            choices=["Beginner", "Intermediate", "Advanced"],
            value="Beginner",
            label="Your Level"
        )

        project_goal = gr.Textbox(
            label="Your Goal",
            placeholder="e.g. Build a portfolio website"
        )

        project_button = gr.Button(
            "Generate Projects",
            variant="primary"
        )

        project_output = gr.Markdown()

        project_button.click(
            generate_ai_project,
            inputs=[
                project_skill,
                project_level,
                project_goal
            ],
            outputs=project_output
        )

    # TAB 6: PROGRESS TRACKER

    with gr.Tab("📈 Progress Tracker"):

        gr.Markdown(
            """
            ## Track Your Weekly Learning Progress

            Select the tasks you have completed.
            """
        )

        progress_tasks = gr.CheckboxGroup(
            choices=TRACKER_TASKS,
            label="Completed Learning Tasks"
        )

        progress_button = gr.Button(
            "Update My Progress",
            variant="primary"
        )

        progress_output = gr.Markdown()

        progress_button.click(
            update_progress,
            inputs=progress_tasks,
            outputs=progress_output
        )

    gr.Markdown(
        """
        ---
        **AI Learning Roadmap Generator** | Powered by Python,
        Gradio and Groq AI.
        """
    )


# ==========================================
# 10. START APPLICATION
# ==========================================

if __name__ == "__main__":

    demo.queue()

    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", 7860))
    )

