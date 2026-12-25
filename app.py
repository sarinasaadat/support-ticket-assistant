import logging
import requests
import streamlit as st


API_URL = "http://127.0.0.1:8000"


st.set_page_config(
    page_title="Resolve | Support Workspace",
    layout="wide",
    initial_sidebar_state="collapsed"
)


st.markdown("""
<style>

    .block-container {
        max-width: 1250px;
        padding-top: 2.5rem;
        padding-bottom: 3rem;
    }

    .brand {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 24px;
    }

    .brand-logo {
        width: 40px;
        height: 40px;
        background: #253B70;
        color: white;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 23px;
        font-weight: 600;
    }

    .brand-name {
        font-size: 25px;
        font-weight: 650;
        letter-spacing: -1px;
        color: #17233C;
    }

    h1 {
        font-size: 32px !important;
        font-weight: 650 !important;
        letter-spacing: -1px;
    }

    h2 {
        font-size: 21px !important;
        font-weight: 600 !important;
    }

    h3 {
        font-size: 18px !important;
        font-weight: 600 !important;
    }

    .st-key-search_form,
    .st-key-answer_card,
    .st-key-source_card,
    .st-key-examples_card,
    .st-key-knowledge_card {
        background: #FFFFFF;
        border-radius: 12px;
        padding: 12px;
    }

    .st-key-search_form textarea {
        background-color: #F8FAFC;
    }

    button[kind="primaryFormSubmit"],
    button[data-testid="stBaseButton-primaryFormSubmit"] {
        background-color: #253B70 !important;
        border-color: #253B70 !important;
        color: #FFFFFF !important;
        font-weight: 500;
        min-height: 42px;
    }

    button[kind="primaryFormSubmit"]:hover,
    button[data-testid="stBaseButton-primaryFormSubmit"]:hover {
        background-color: #1B2C54 !important;
        border-color: #1B2C54 !important;
    }

    [data-testid="stTabs"] button[role="tab"] {
        color: #64748B !important;
    }

    [data-testid="stTabs"] button[role="tab"]:hover {
        color: #253B70 !important;
        background-color: transparent !important;
    }

    [data-testid="stTabs"] button[aria-selected="true"] {
        color: #253B70 !important;
        font-weight: 600 !important;
    }

    [data-testid="stTabs"] [data-baseweb="tab-highlight"] {
        background-color: #253B70 !important;
    }

</style>
""", unsafe_allow_html=True)


# API functions

def load_documents():

    try:

        response = requests.get(
            f"{API_URL}/tickets",
            timeout=10
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.RequestException:

        st.warning("Knowledge base is unavailable.")

        return []


def ask_api(query):

    response = requests.post(
        f"{API_URL}/ask",
        json={"query": query},
        timeout=60
    )

    response.raise_for_status()

    return response.json()


def select_example(issue):

    st.session_state["issue_query"] = issue


# Application header

st.markdown("""
<div class="brand">
    <div class="brand-logo">R</div>
    <div class="brand-name">Resolve</div>
</div>
""", unsafe_allow_html=True)


documents = load_documents()


assistant_tab, knowledge_tab = st.tabs(
    ["Assistant", "Knowledge base"]
)


# Assistant page

with assistant_tab:

    st.title("Support workspace")

    st.caption(
        "Find solutions from previous support cases."
    )

    left, right = st.columns(
        [1.8, 1],
        gap="large"
    )

    with left:

        with st.form("search_form"):

            st.subheader("Describe the issue")

            query = st.text_area(
                "Issue description",
                key="issue_query",
                label_visibility="collapsed",
                placeholder="Enter the reported issue...",
                height=140
            )

            submitted = st.form_submit_button(
                "Find solution",
                type="primary"
            )

        if submitted:

            st.session_state["result"] = None

            if not query.strip():

                st.warning(
                    "Please enter an issue description."
                )

            else:

                try:

                    with st.spinner("Finding a solution..."):

                        result = ask_api(query)

                    st.session_state["result"] = {
                        "ticket": result.get("ticket"),
                        "score": result["similarity_score"],
                        "answer": result["answer"]
                    }

                except requests.exceptions.RequestException:

                    logging.exception("API request failed")

                    st.error(
                        "Unable to complete your request. "
                        "Please try again."
                    )

        result = st.session_state.get("result")

        if result is not None:

            if result["ticket"] is None:

                st.warning(
                    "No relevant support record was found."
                )

            else:

                with st.container(
                    border=True,
                    key="answer_card"
                ):

                    st.subheader("Recommended solution")

                    st.write(result["answer"])


    with right:

        result = st.session_state.get("result")

        if result and result["ticket"] is not None:

            ticket = result["ticket"]
            score = result["score"]

            with st.container(
                border=True,
                key="source_card"
            ):

                st.subheader("Source record")

                st.metric(
                    "Ticket reference",
                    ticket["metadata"]["id"]
                )

                st.metric(
                    "Relevance score",
                    f"{score:.4f}"
                )

                st.progress(
                    max(0.0, min(1.0, score))
                )

                st.divider()

                st.caption("Reported issue")

                st.write(ticket["text"])

                st.caption("Original resolution")

                st.write(
                    ticket["metadata"]["resolution"]
                )

        else:

            with st.container(
                border=True,
                key="examples_card"
            ):

                st.subheader("Common issues")

                for index, document in enumerate(documents[:4]):

                    issue = document["text"]

                    st.button(
                        issue,
                        key=f"example_{index}",
                        on_click=select_example,
                        args=(issue,),
                        use_container_width=True
                    )


# Knowledge base page

with knowledge_tab:

    st.title("Knowledge base")

    st.caption(
        f"{len(documents)} support records"
    )

    with st.container(
        border=True,
        key="knowledge_card"
    ):

        search = st.text_input(
            "Search records",
            placeholder="Search by reference or keyword..."
        )

        records = [
            {
                "Reference": document["metadata"]["id"],
                "Issue": document["text"],
                "Resolution": document["metadata"]["resolution"]
            }
            for document in documents
        ]

        if search.strip():

            records = [
                record for record in records
                if any(
                    search.lower() in str(value).lower()
                    for value in record.values()
                )
            ]

        if records:

            st.dataframe(
                records,
                hide_index=True,
                use_container_width=True
            )

        else:

            st.info("No records to display.")