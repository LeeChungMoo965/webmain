import streamlit as st
import firebase_admin 
from firebase_admin import firestore, credentials
import datetime
import json
key_dict = json.loads(st.secrets["firebase_key"])
cred = credentials.Certificate(key_dict)
if not firebase_admin._apps:
    firebase_admin.initialize_app(cred)

db = firestore.client()


if "login" not in st.session_state:
    st.session_state["login"] = False
if st.session_state["login"]:
    st.title("스마트 다이어리")

    if st.button("로그아웃"):
        st.session_state["login"] = False
        st.rerun()
else:
    tab1, tab2 = st.tabs(["로그인", "회원가입"])

    with tab1:
        
        st.header("로그인")
        login_id = st.text_input("아이디", key="login_id")
        login_pw = st.text_input("비밀번호", type="password", key="login_pw")
       
        if st.button("로그인"):
            if not login_id or not login_pw:
                st.warning("아이디와 비밀번호를 모두 입력해주세요")
            else:

                user_doc= db.collection("users").document(login_id).get()
                if user_doc.exists and user_doc.to_dict()["password"] == login_pw:
                    st.session_state["login"] = True
                    st.session_state["user_id"] = login_id
                    st.rerun()
                    
                        
                        
                else:
                    st.error("아이디 또는 비밀번호가 틀렸습니다.")

    with tab2:
        st.button("회원가입")
        new_id = st.text_input("사용할 아이디: ", key="new_id")
        new_pw = st.text_input("사용할 비밀번호: ", type="password", key="new_pw")
        confirm_pw = st.text_input("비밀번호 확인: ", type="password", key="confirm_pw")
        if st.button("가입하기"):
            if new_pw != confirm_pw:
                st.error("비밀번호가 일치하지 않습니다.")
            elif not new_id or not new_pw:
                st.error("아이디와 비밀번호를 모두 입력해주세요.")
            else:
                db.collection("users").document(new_id).set({"password": new_pw})
                st.success("회원가입 완료! 로그인 탭에서 접속하세요.")
                st.rerun()
if st.session_state["login"]:
    
    with st.sidebar:
        today = datetime.date.today()
        st.header("오늘 정보")
        st.text(f"날짜: {datetime.date.today()}")
        
        if st.button("응원받기"):
            st.success("응원")
    
        
    with st.form("input_from"):         
        title = st.title("일정목록")
        select = st.selectbox("카테고리",["공부", "운동"])
        task1 = st.text_input("할 일을 적으세요")
        
        sub = st.form_submit_button("추가")
    if sub:
        st.write("일정이 추가됨!")


    if sub and task1 and select:
        db.collection("todos").add({
            "content1": task1, 
            "selectbox1": select,
            "at": firestore.SERVER_TIMESTAMP
        })
        st.rerun()
    docs=db.collection("todos").stream()
    for doc in docs:

        todo = doc.to_dict()

        col1, col2, col3= st.columns([3,3,3])
        with col1:
            selectbox_val = todo.get("selectbox1", "선택없음")
            aa = todo["content1"]

            st.info(f"{selectbox_val}: {aa}")
  
        with col2:
            
            if st.button("삭제", key=doc.id):
                db.collection("todos").document(doc.id).delete()
                st.success("삭제 되었습니다")
                st.rerun()
        with col3:
        
            st.info(f"{datetime.date.today()}")
        
       
        

    
    # 계산기 코드
    with st.form("number_input"):
        c = st.title("계산기")
        col1, col2, col3, col4= st.columns([3, 2, 3, 2])
        
        
        with col1:
            a = st.number_input("1숫자입력")
        with col2:
            f = st.selectbox("연산기호",["+", "-", "/", "*", "%"])
        with col3:
            b = st.number_input("2숫자입력")
        with col4:
            e = st.form_submit_button("실행")
        
    if a and b and f and e:
            
        if f == "+":
            st.info(a + b)
        elif f == "-":
            st.info(a - b)
        elif f == "*":
            st.info(a * b)
        elif f == "/":
            st.info(a / b)
        elif f == "%":
            st.info(a % b)
        else:
            st.info("없는 연산자입니다.")

    