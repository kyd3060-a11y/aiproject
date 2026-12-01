
import streamlit as st
import streamlit.components.v1 as components
from openai import OpenAI
import json


# ==========================================
# 1. 기본 설정
# ==========================================

st.set_page_config(
    page_title="AI 소감문 작성 도우미",
    page_icon="📝",
    layout="centered"
)

st.title("📝 AI 소감문 작성 도우미")
st.write(
    "교육이나 활동에 참여한 경험을 입력하면 "
    "AI가 나의 생각을 바탕으로 소감문을 작성해 줍니다."
)

st.divider()


# ==========================================
# 2. 소감문 단어 데이터
# ==========================================

word_categories = {
    "1. 배움과 깨달음": {
        "통찰": "사물이나 현상을 꿰뚫어 보는 깊은 이해력",
        "성찰": "자신의 마음이나 행동을 깊이 살피는 과정",
        "깨달음": "생각이나 경험을 통해 새로운 이치를 알게 되는 순간",
        "관점": "사물이나 현상을 바라보는 자신만의 시각과 태도",
        "영감": "창조적인 생각이나 새로운 의욕을 불러일으키는 자극"
    },

    "2. 성장과 변화": {
        "도약": "한 단계 더 높은 수준으로 발전해 나아가는 모습",
        "극복": "어려운 조건이나 힘든 상황을 이겨내는 과정",
        "자양분": "앞으로의 성장에 밑거름이 되는 소중한 경험",
        "원동력": "어떤 일을 추진하거나 지속하게 만드는 핵심적인 힘",
        "이정표": "앞으로 나아갈 방향을 알려주는 중요한 기준점"
    },

    "3. 감동과 감사": {
        "전율": "감동이나 놀라움으로 강렬하게 느끼는 감정",
        "울림": "마음속 깊이 오래 남는 감동이나 여운",
        "유대감": "서로 깊이 연결되어 있다고 느끼는 친밀한 감정",
        "헌신": "몸과 마음을 바쳐 애쓴 타인의 노고",
        "보람": "힘든 과정을 거친 뒤 얻게 되는 뿌듯하고 값진 결과"
    },

    "4. 다짐과 미래": {
        "실천": "머리로 이해한 내용을 실제 행동으로 옮기는 태도",
        "지속성": "일회성에 그치지 않고 꾸준히 이어가려는 의지",
        "책임감": "맡은 역할을 끝까지 해내려는 마음가짐",
        "기여": "공동체나 사회에 도움이 되도록 힘을 보태는 일",
        "지평": "앞으로 펼쳐질 새로운 가능성이나 활동 영역의 확장"
    }
}


# ==========================================
# 3. 세션 상태 초기화
# ==========================================

if "generated_text" not in st.session_state:
    st.session_state.generated_text = ""

if "editable_result" not in st.session_state:
    st.session_state.editable_result = ""


# ==========================================
# 4. 교육 정보 입력
# ==========================================

st.subheader("① 어떤 교육이나 활동이었나요?")

education = st.text_input(
    "교육 및 활동 이름",
    placeholder="예: 식품 위생 교육, 진로 체험 교육, 인공지능 교육"
)

st.divider()


# ==========================================
# 5. 단어 선택
# ==========================================

st.subheader("② 소감문에 넣을 단어를 선택하세요.")

st.caption(
    "4개 카테고리에서 최소 5개, 최대 15개까지 선택할 수 있습니다."
)

selected_words = []
selected_count = 0

for category, words in word_categories.items():

    with st.expander(category, expanded=True):

        word_list = list(words.items())

        for i in range(0, len(word_list), 2):

            cols = st.columns(2)

            for j, col in enumerate(cols):

                index = i + j

                if index >= len(word_list):
                    continue

                word, meaning = word_list[index]

                key = f"word_{word}"

                checked = st.session_state.get(key, False)

                with col:

                    selected = st.checkbox(
                        f"**{word}**",
                        key=key,
                        disabled=(
                            selected_count >= 15 and not checked
                        ),
                        help=meaning
                    )

                    st.caption(meaning)

                if selected:
                    selected_words.append(word)
                    selected_count += 1


# 선택 개수 표시

st.write("")

col1, col2 = st.columns(2)

with col1:
    st.metric("현재 선택한 단어", f"{selected_count}개")

with col2:
    st.metric("선택 가능한 최대 단어", "15개")

if selected_count < 5:
    st.warning("단어를 최소 5개 선택해 주세요.")

elif selected_count >= 5:
    st.success(f"{selected_count}개의 단어를 선택했습니다.")


st.divider()


# ==========================================
# 6. 간단한 소감 입력
# ==========================================

st.subheader("③ 자신의 생각이나 소감을 입력하세요.")

reflection = st.text_area(
    "교육을 통해 무엇을 느끼고 배웠나요?",
    placeholder=(
        "예: 이번 교육을 통해 평소에 몰랐던 내용을 새롭게 알게 되었다. "
        "특히 실제 사례를 살펴보면서 교육 내용이 일상생활과 "
        "어떻게 연결되는지 생각해 볼 수 있었다."
    ),
    height=150
)

st.divider()


# ==========================================
# 7. 원하는 글자 수 설정
# ==========================================

st.subheader("④ 소감문 분량을 설정하세요.")

target_length = st.number_input(
    "원하는 소감문 글자 수",
    min_value=100,
    max_value=3000,
    value=500,
    step=50
)

st.caption(
    "공백을 포함한 글자 수를 기준으로 작성합니다. "
    "AI가 지정한 분량에 최대한 가깝게 작성합니다."
)

st.divider()


# ==========================================
# 8. GPT 소감문 작성 함수
# ==========================================

def generate_review(
    client,
    education,
    reflection,
    selected_words,
    target_length
):

    words_text = ", ".join(selected_words)

    system_prompt = """
당신은 고등학생의 교육 활동 소감문 작성을 돕는 글쓰기 전문가입니다.

다음 기준을 반드시 지켜서 소감문을 작성하세요.

1. 학생이 실제로 입력한 경험과 생각을 가장 중요하게 반영합니다.
2. 학생이 직접 작성한 것처럼 자연스럽고 진정성 있게 작성합니다.
3. 학교 과제 및 학교생활기록부에 활용하기 적합한 격식 있는 문체를 사용합니다.
4. 단순히 교육 내용을 나열하지 말고 구체적으로 무엇을 배우고 느꼈는지 표현합니다.
5. 배운 점, 개인적인 생각, 앞으로의 실천과 다짐이 자연스럽게 이어지도록 합니다.
6. 입력하지 않은 경험이나 사실을 임의로 만들어 내지 않습니다.
7. 지나치게 어려운 표현이나 과장된 표현을 사용하지 않습니다.
8. 선택된 단어는 모든 단어를 정확한 형태 그대로 반드시 포함합니다.
9. 단어를 억지로 나열하지 말고 문맥에 맞게 자연스럽게 활용합니다.
10. 완성된 소감문 외에 제목, 해설, 인사말은 출력하지 않습니다.
11. 사용자의 글자 수 요청을 최대한 정확하게 지킵니다.
"""

    user_prompt = f"""
[교육 및 활동 이름]
{education}

[학생이 직접 입력한 소감]
{reflection}

[소감문에 반드시 포함할 단어]
{words_text}

[목표 글자 수]
약 {target_length}자 (공백 포함)

위 내용을 바탕으로 소감문을 작성해 주세요.

선택한 단어는 하나도 빠뜨리지 말고 모두 포함해야 합니다.

학생의 실제 생각과 경험이 잘 드러나도록 구체적으로 작성하고,
학교 제출에 적합하면서도 지나치게 AI가 쓴 것처럼
딱딱하지 않은 자연스러운 글로 완성해 주세요.
"""

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        temperature=0.7,
        max_tokens=4000
    )

    result = response.choices[0].message.content.strip()

    # 선택 단어가 빠졌는지 확인
    missing_words = [
        word for word in selected_words
        if word not in result
    ]

    # 빠진 단어가 있다면 한 번 더 수정 요청
    if missing_words:

        correction_prompt = f"""
다음 소감문을 자연스럽게 수정해 주세요.

반드시 추가해야 하는 단어:
{", ".join(missing_words)}

수정 기준:
1. 기존 소감문의 내용과 학생의 생각을 유지합니다.
2. 빠진 단어를 모두 정확한 형태로 포함합니다.
3. 문장이 어색하지 않도록 자연스럽게 연결합니다.
4. 약 {target_length}자 분량을 유지합니다.
5. 소감문만 출력합니다.

기존 소감문:
{result}
"""

        correction = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": correction_prompt
                }
            ],
            temperature=0.5,
            max_tokens=4000
        )

        result = correction.choices[0].message.content.strip()

    return result


# ==========================================
# 9. 소감문 생성 버튼
# ==========================================

st.subheader("⑤ 소감문 작성하기")

generate_button = st.button(
    "✨ AI 소감문 생성하기",
    type="primary",
    use_container_width=True
)

if generate_button:

    if not education.strip():
        st.error("교육 및 활동 이름을 입력해 주세요.")

    elif selected_count < 5:
        st.error("단어를 최소 5개 이상 선택해 주세요.")

    elif selected_count > 15:
        st.error("단어는 최대 15개까지 선택할 수 있습니다.")

    elif not reflection.strip():
        st.error("간단한 소감을 입력해 주세요.")

    else:

        try:

            api_key = st.secrets.get("gpt_api")

            if not api_key:
                st.error(
                    "GPT API 키를 찾을 수 없습니다. "
                    "Streamlit Secrets 설정을 확인해 주세요."
                )

            else:

                client = OpenAI(api_key=api_key)

                with st.spinner(
                    "AI가 입력한 내용을 바탕으로 소감문을 작성하고 있습니다..."
                ):

                    result = generate_review(
                        client=client,
                        education=education,
                        reflection=reflection,
                        selected_words=selected_words,
                        target_length=int(target_length)
                    )

                st.session_state.generated_text = result
                st.session_state.editable_result = result

                st.success("소감문 작성이 완료되었습니다!")

        except Exception as e:

            st.error(
                "소감문 생성 중 오류가 발생했습니다. "
                "API 키와 인터넷 연결, 사용량을 확인해 주세요."
            )

            st.exception(e)


# ==========================================
# 10. 소감문 결과 표시 및 직접 수정
# ==========================================

if st.session_state.generated_text:

    st.divider()

    st.subheader("📄 완성된 소감문")

    st.info(
        "아래 입력창에서 소감문을 자유롭게 수정할 수 있습니다."
    )

    edited_text = st.text_area(
        "소감문",
        key="editable_result",
        height=350,
        label_visibility="collapsed"
    )

    # 글자 수 계산
    char_count = len(edited_text)

    st.metric(
        "현재 소감문 글자 수 (공백 포함)",
        f"{char_count:,}자"
    )

    # 선택 단어 포함 여부 확인
    # 편집한 내용에도 적용
    missing_after_edit = [
        word for word in [
            word
            for category in word_categories.values()
            for word in category.keys()
            if st.session_state.get(f"word_{word}", False)
        ]
        if word not in edited_text
    ]

    if missing_after_edit:
        st.warning(
            "현재 수정된 글에서 다음 선택 단어가 빠져 있습니다: "
            + ", ".join(missing_after_edit)
        )

    # 복사 기능
    st.write("")

    safe_text = json.dumps(
        edited_text,
        ensure_ascii=False
    ).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")

    copy_html = f"""
    <div style="font-family: sans-serif;">
        <button
            onclick="copyReview()"
            style="
                width: 100%;
                padding: 12px;
                background-color: #2563eb;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
                cursor: pointer;
            "
        >
            📋 소감문 복사하기
        </button>

        <p id="copy_status"
           style="text-align:center; font-size:13px; margin-top:8px;">
        </p>
    </div>

    <script>
        const reviewText = {safe_text};

        async function copyReview() {{
            const status = document.getElementById("copy_status");

            try {{
                if (navigator.clipboard && window.isSecureContext) {{
                    await navigator.clipboard.writeText(reviewText);
                }} else {{
                    throw new Error("Clipboard unavailable");
                }}

                status.innerText = "복사가 완료되었습니다!";
            }} catch (error) {{
                const textarea = document.createElement("textarea");
                textarea.value = reviewText;
                textarea.style.position = "fixed";
                textarea.style.left = "-9999px";

                document.body.appendChild(textarea);
                textarea.select();

                const copied = document.execCommand("copy");
                document.body.removeChild(textarea);

                status.innerText = copied
                    ? "복사가 완료되었습니다!"
                    : "복사에 실패했습니다. 직접 선택해서 복사해 주세요.";
            }}
        }}
    </script>
    """

    components.html(
        copy_html,
        height=75
    )

    st.caption(
        "※ 글자 수는 공백과 문장부호를 포함한 전체 문자 수입니다."
    )

</>
