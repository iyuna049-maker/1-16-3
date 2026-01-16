import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import platform

# -----------------------------------------------------------------------------
# [1] 한글 폰트 자동 설정 (깨짐 방지)
# -----------------------------------------------------------------------------
system_name = platform.system()
if system_name == 'Windows':
    plt.rc('font', family='Malgun Gothic')
elif system_name == 'Darwin':  # Mac
    plt.rc('font', family='AppleGothic')
else:
    plt.rc('font', family='NanumGothic') # Streamlit Cloud / Linux

plt.rcParams['axes.unicode_minus'] = False 

# -----------------------------------------------------------------------------
# [2] 페이지 기본 설정
# -----------------------------------------------------------------------------
st.set_page_config(page_title="무역보험 사고발생 현황 분석", layout="wide")
st.title("🚢 한국무역보험공사 사고발생 현황 분석기")

# 파일 이름 (사용자가 요청한 파일명)
file_path = '한국무역보험공사_무역보험 사고발생 현황_20200428.csv'

# -----------------------------------------------------------------------------
# [3] 데이터 로드 함수 (인코딩 자동 해결 + 숫자 쉼표 처리)
# -----------------------------------------------------------------------------
@st.cache_data
def load_data_robust(path):
    # 공공데이터에서 자주 쓰이는 인코딩 목록
    encodings = ['cp949', 'euc-kr', 'utf-8', 'utf-8-sig']
    
    for enc in encodings:
        try:
            # thousands=',' : '1,000,000' 같은 문자를 숫자 1000000으로 자동 변환
            df = pd.read_csv(path, encoding=enc, thousands=',')
            return df, enc
        except:
            continue
    return None, None

# -----------------------------------------------------------------------------
# [4] 메인 분석 로직
# -----------------------------------------------------------------------------
try:
    df, applied_enc = load_data_robust(file_path)

    if df is None:
        st.error(f"❌ '{file_path}' 파일을 읽을 수 없습니다. 파일이 폴더에 있는지 확인해주세요.")
    else:
        st.success(f"✅ 데이터 로드 성공! (적용된 인코딩: {applied_enc})")

        # 1. 데이터 미리보기
        with st.expander("📄 원본 데이터 미리보기 (클릭)", expanded=True):
            st.dataframe(df.head(10), use_container_width=True)
            st.caption(f"총 데이터 건수: {len(df)}건 / 컬럼 수: {len(df.columns)}개")

        st.divider()

        # 2. 데이터 컬럼 자동 분류 (문자형 vs 숫자형)
        # object: 국가명, 사고사유 등 / number: 사고금액 등
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object']).columns.tolist()

        # 화면을 좌우로 나눔
        col_left, col_right = st.columns([1, 1])

        # [왼쪽] 범주형 데이터 분석 (예: 국가별 사고 건수)
        with col_left:
            st.subheader("📊 항목별 사고 건수 (막대 그래프)")
            if len(categorical_cols) > 0:
                selected_cat = st.selectbox("분석할 항목(문자열)을 선택하세요:", categorical_cols)
                
                # 상위 10개만 추려서 보여주기 (데이터가 너무 많을 경우를 대비)
                top_n = st.slider(f"상위 몇 개 항목을 볼까요?", 5, 20, 10, key='slider_cat')
                
                # 데이터 집계
                chart_data = df[selected_cat].value_counts().nlargest(top_n)
                
                # 그래프 그리기
                fig1, ax1 = plt.subplots(figsize=(8, 5))
                sns.barplot(x=chart_data.values, y=chart_data.index, ax=ax1, palette="viridis")
                ax1.set_title(f"[{selected_cat}] 상위 {top_n}개 빈도")
                ax1.set_xlabel("건수")
                st.pyplot(fig1)
            else:
                st.info("문자로 된 데이터(예: 국가명)가 없습니다.")

        # [오른쪽] 수치형 데이터 분석 (예: 사고 금액 분포)
        with col_right:
            st.subheader("💰 금액/수치 분포 (히스토그램)")
            if len(numeric_cols) > 0:
                selected_num = st.selectbox("분석할 항목(숫자)을 선택하세요:", numeric_cols)
                
                # 그래프 그리기
                fig2, ax2 = plt.subplots(figsize=(8, 5))
                sns.histplot(df[selected_num], ax=ax2, kde=True, color="#ff6347")
                ax2.set_title(f"[{selected_num}] 데이터 분포")
                ax2.set_ylabel("빈도수")
                
                # x축 숫자가 너무 크면(예: 10억) 과학적 표기법(1e9)이 나오므로 일반 숫자로 변환
                ax2.ticklabel_format(style='plain', axis='x') 
                plt.xticks(rotation=45) # x축 글씨 겹치지 않게 회전
                
                st.pyplot(fig2)
            else:
                st.info("숫자로 된 데이터(예: 금액)가 없습니다.")

except FileNotFoundError:
    st.error("❌ 파일을 찾을 수 없습니다. csv 파일을 업로드했는지 확인해주세요.")
except Exception as e:
    st.error(f"❌ 오류가 발생했습니다: {e}")