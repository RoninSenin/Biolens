import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from Bio import SeqIO
from io import StringIO

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="BioLens",
    page_icon="🧬",
    layout="wide"
)

# =========================================================
# CUSTOM STYLE
# =========================================================

st.markdown("""
<style>
    .main {
        background-color: #07111f;
    }

    .block-container {
        padding-top: 2rem;
    }

    .title {
        font-size: 3.2rem;
        font-weight: 800;
        color: #00e5ff;
    }

    .subtitle {
        font-size: 1.15rem;
        color: #a9b7c6;
        margin-bottom: 25px;
    }

    .card {
        background-color: #101d2e;
        padding: 20px;
        border-radius: 15px;
        border: 1px solid #20344d;
    }
</style>
""", unsafe_allow_html=True)

# =========================================================
# HEADER
# =========================================================

st.markdown(
    '<div class="title">🧬 BioLens</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Turn complex biological data into clear, interactive insights.'
    '</div>',
    unsafe_allow_html=True
)

st.divider()

# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.title("🔬 BioLens")

mode = st.sidebar.radio(
    "Choose analysis mode",
    [
        "📊 Gene Expression",
        "🧬 DNA / FASTA"
    ]
)

st.sidebar.markdown("---")

st.sidebar.info(
    "BioLens is an educational and research-oriented "
    "bioinformatics analysis tool."
)

# =========================================================
# GENE EXPRESSION ANALYSIS
# =========================================================

if mode == "📊 Gene Expression":

    st.header("📊 Gene Expression Analyzer")

    uploaded_file = st.file_uploader(
        "Upload a gene-expression CSV file",
        type=["csv"]
    )

    # -----------------------------------------------------
    # DEMO DATASET
    # -----------------------------------------------------

    if uploaded_file is None:

        st.info(
            "Don't have a dataset? Try the built-in demonstration dataset."
        )

        if st.button("🚀 Load Demo Dataset"):

            np.random.seed(42)

            genes = [
                "TP53",
                "BRCA1",
                "BRCA2",
                "EGFR",
                "MYC",
                "KRAS",
                "PTEN",
                "AKT1",
                "PIK3CA",
                "APC",
                "RB1",
                "CDK2",
                "CDK4",
                "BRAF",
                "NRAS"
            ]

            expression = np.random.uniform(
                1,
                10,
                len(genes)
            )

            demo_df = pd.DataFrame({
                "Gene": genes,
                "Expression": expression
            })

            st.session_state["dataset"] = demo_df

    else:

        try:

            df = pd.read_csv(uploaded_file)

            st.session_state["dataset"] = df

        except Exception as error:

            st.error(
                f"Unable to read the CSV file: {error}"
            )

            st.stop()

    # -----------------------------------------------------
    # DISPLAY DATASET
    # -----------------------------------------------------

    if "dataset" in st.session_state:

        df = st.session_state["dataset"]

        st.subheader("📋 Dataset Preview")

        st.dataframe(
            df.head(20),
            use_container_width=True
        )

        # -------------------------------------------------
        # DATASET STATISTICS
        # -------------------------------------------------

        st.divider()

        st.subheader("🔍 Dataset Overview")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Rows",
                df.shape[0]
            )

        with col2:
            st.metric(
                "Columns",
                df.shape[1]
            )

        with col3:
            st.metric(
                "Missing Values",
                int(df.isna().sum().sum())
            )

        with col4:
            st.metric(
                "Numeric Columns",
                len(
                    df.select_dtypes(
                        include=np.number
                    ).columns
                )
            )

        # -------------------------------------------------
        # NUMERIC DATA
        # -------------------------------------------------

        numeric_columns = df.select_dtypes(
            include=np.number
        ).columns.tolist()

        if numeric_columns:

            st.divider()

            st.subheader("📈 Statistical Analysis")

            selected_column = st.selectbox(
                "Select a numeric variable",
                numeric_columns
            )

            data = df[selected_column].dropna()

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric(
                    "Mean",
                    f"{data.mean():.2f}"
                )

            with col2:
                st.metric(
                    "Median",
                    f"{data.median():.2f}"
                )

            with col3:
                st.metric(
                    "Minimum",
                    f"{data.min():.2f}"
                )

            with col4:
                st.metric(
                    "Maximum",
                    f"{data.max():.2f}"
                )

            # -------------------------------------------------
            # HISTOGRAM
            # -------------------------------------------------

            fig = px.histogram(
                df,
                x=selected_column,
                title=f"Distribution of {selected_column}",
                color_discrete_sequence=["#00e5ff"]
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="#07111f",
                plot_bgcolor="#07111f"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            # -------------------------------------------------
            # TOP EXPRESSED GENES
            # -------------------------------------------------

            st.subheader("🏆 Highest Values")

            top_values = df.sort_values(
                selected_column,
                ascending=False
            ).head(10)

            st.dataframe(
                top_values,
                use_container_width=True
            )

        else:

            st.warning(
                "No numeric columns were found in this dataset."
            )

        # -------------------------------------------------
        # CORRELATION MATRIX
        # -------------------------------------------------

        if len(numeric_columns) >= 2:

            st.divider()

            st.subheader("🔗 Correlation Analysis")

            correlation = df[numeric_columns].corr()

            fig = px.imshow(
                correlation,
                text_auto=True,
                color_continuous_scale="RdBu_r",
                title="Correlation Matrix"
            )

            fig.update_layout(
                template="plotly_dark"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        # -------------------------------------------------
        # AUTOMATED INSIGHTS
        # -------------------------------------------------

        st.divider()

        st.subheader("🤖 BioLens Insights")

        if numeric_columns:

            for column in numeric_columns:

                data = df[column].dropna()

                if len(data) > 1:

                    mean = data.mean()
                    std = data.std()

                    if std > mean:

                        st.write(
                            f"🔴 **{column}** shows relatively high "
                            "variation across observations."
                        )

                    else:

                        st.write(
                            f"🟢 **{column}** shows relatively moderate "
                            "variation across observations."
                        )

        st.caption(
            "These insights are statistical observations and "
            "should not be interpreted as clinical conclusions."
        )


# =========================================================
# DNA / FASTA ANALYSIS
# =========================================================

elif mode == "🧬 DNA / FASTA":

    st.header("🧬 DNA Sequence Analyzer")

    uploaded_file = st.file_uploader(
        "Upload a FASTA sequence",
        type=["fasta", "fa", "txt"]
    )

    if uploaded_file is None:

        st.info(
            "Upload a FASTA file to begin DNA sequence analysis."
        )

    else:

        try:

            contents = uploaded_file.read().decode(
                "utf-8"
            )

            records = list(
                SeqIO.parse(
                    StringIO(contents),
                    "fasta"
                )
            )

            if not records:

                st.error(
                    "No valid FASTA sequences were detected."
                )

                st.stop()

            st.success(
                f"Successfully loaded {len(records)} sequence(s)."
            )

            # -------------------------------------------------
            # SELECT SEQUENCE
            # -------------------------------------------------

            selected_record = st.selectbox(
                "Select a sequence",
                records,
                format_func=lambda record: record.id
            )

            sequence = selected_record.seq

            # -------------------------------------------------
            # BASIC SEQUENCE STATISTICS
            # -------------------------------------------------

            length = len(sequence)

            gc_count = (
                sequence.count("G") +
                sequence.count("C")
            )

            gc_percentage = (
                (gc_count / length) * 100
                if length > 0
                else 0
            )

            at_percentage = 100 - gc_percentage

            col1, col2, col3 = st.columns(3)

            with col1:

                st.metric(
                    "Sequence Length",
                    f"{length} bp"
                )

            with col2:

                st.metric(
                    "GC Content",
                    f"{gc_percentage:.2f}%"
                )

            with col3:

                st.metric(
                    "AT Content",
                    f"{at_percentage:.2f}%"
                )

            # -------------------------------------------------
            # NUCLEOTIDE COMPOSITION
            # -------------------------------------------------

            st.divider()

            st.subheader("🧪 Nucleotide Composition")

            nucleotide_counts = {
                "A": sequence.count("A"),
                "T": sequence.count("T"),
                "G": sequence.count("G"),
                "C": sequence.count("C")
            }

            nucleotide_df = pd.DataFrame({
                "Nucleotide": list(
                    nucleotide_counts.keys()
                ),
                "Count": list(
                    nucleotide_counts.values()
                )
            })

            fig = px.bar(
                nucleotide_df,
                x="Nucleotide",
                y="Count",
                color="Nucleotide",
                title="Nucleotide Distribution",
                color_discrete_sequence=[
                    "#00e5ff",
                    "#00ff9d",
                    "#ffcc00",
                    "#ff4d6d"
                ]
            )

            fig.update_layout(
                template="plotly_dark"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            # -------------------------------------------------
            # SEQUENCE TOOLS
            # -------------------------------------------------

            st.subheader("🧬 Sequence Tools")

            col1, col2 = st.columns(2)

            with col1:

                st.write("**Reverse Complement**")

                reverse_complement = (
                    sequence.reverse_complement()
                )

                st.code(
                    str(reverse_complement)
                )

            with col2:

                st.write("**First 100 Bases**")

                st.code(
                    str(sequence[:100])
                )

            # -------------------------------------------------
            # CODON ANALYSIS
            # -------------------------------------------------

            st.subheader("🧬 Codon Analysis")

            codons = [
                str(
                    sequence[i:i + 3]
                )
                for i in range(
                    0,
                    len(sequence) - 2,
                    3
                )
            ]

            if codons:

                codon_counts = (
                    pd.Series(codons)
                    .value_counts()
                    .head(10)
                )

                codon_df = pd.DataFrame({
                    "Codon": codon_counts.index,
                    "Count": codon_counts.values
                })

                fig = px.bar(
                    codon_df,
                    x="Codon",
                    y="Count",
                    title="Most Common Codons",
                    color_discrete_sequence=[
                        "#00e5ff"
                    ]
                )

                fig.update_layout(
                    template="plotly_dark"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            # -------------------------------------------------
            # SUMMARY
            # -------------------------------------------------

            st.divider()

            st.subheader("📄 BioLens Summary")

            st.markdown(
                f"""
                **Sequence:** `{selected_record.id}`

                **Length:** `{length}` base pairs

                **GC Content:** `{gc_percentage:.2f}%`

                **AT Content:** `{at_percentage:.2f}%`

                **Sequences Loaded:** `{len(records)}`
                """
            )

            st.warning(
                "BioLens provides educational and research-oriented "
                "analysis. Results should not be treated as medical "
                "diagnoses or clinical conclusions."
            )

        except Exception as error:

            st.error(
                f"Error processing FASTA file: {error}"
            )


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    "🧬 BioLens • Analyze • Visualize • Understand"
)
