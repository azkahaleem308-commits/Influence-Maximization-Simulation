
import streamlit as st
import networkx as nx
import pandas as pd
import matplotlib.pyplot as plt
import random
import io

st.set_page_config(
    page_title="Influence Maximization",
    page_icon="🌐",
    layout="wide"
)

st.title("🌐 Influence Maximization in Social Networks")
st.write("Facebook Social Network Analysis and Information Spread Simulation")

st.sidebar.title("Project Menu")
st.sidebar.write("Upload your Facebook dataset to begin.")

uploaded_file = st.sidebar.file_uploader(
    "Upload Facebook Dataset",
    type=["txt"]
)

if uploaded_file is not None:

    file_content = uploaded_file.getvalue().decode("utf-8")

    G = nx.read_edgelist(
        io.StringIO(file_content),
        nodetype=int,
        create_using=nx.Graph()
    )

    st.success("Facebook Dataset Loaded Successfully!")

    st.header("1. Dataset Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Users", G.number_of_nodes())
    col2.metric("Total Connections", G.number_of_edges())

    avg_degree = sum(dict(G.degree()).values()) / G.number_of_nodes()

    col3.metric("Average Connections", round(avg_degree, 2))
    col4.metric("Network Density", round(nx.density(G), 4))

    st.header("2. Facebook Network Visualization")

    with st.spinner("Creating network graph..."):
        nodes_preview = list(G.nodes())[:300]
        H = G.subgraph(nodes_preview)

        pos = nx.spring_layout(H, seed=42)

        fig, ax = plt.subplots(figsize=(12, 8))

        nx.draw_networkx(
            H,
            pos=pos,
            node_size=12,
            node_color="skyblue",
            edge_color="gray",
            with_labels=False,
            width=0.3,
            ax=ax
        )

        ax.set_title("Facebook Social Network Preview")
        ax.axis("off")

        st.pyplot(fig)
        plt.close(fig)

    st.caption("Graph preview showing up to 300 users.")

    st.header("3. Seed Selection Strategies")

    if st.button("Calculate Influential Users"):

        with st.spinner("Calculating centrality scores..."):

            degree = nx.degree_centrality(G)

            betweenness = nx.betweenness_centrality(
                G,
                k=min(300, G.number_of_nodes()),
                seed=42
            )

            pagerank = nx.pagerank(G)

            random.seed(42)
            random_seeds = random.sample(
                list(G.nodes()),
                min(5, G.number_of_nodes())
            )

            strategies = {
                "Degree Centrality": degree,
                "Betweenness Centrality": betweenness,
                "PageRank": pagerank
            }

            results_table = {}

            for name, scores in strategies.items():
                results_table[name] = sorted(
                    scores,
                    key=scores.get,
                    reverse=True
                )[:5]

            results_table["Random Selection"] = random_seeds

            st.session_state["seed_results"] = results_table
            st.session_state["degree"] = degree
            st.session_state["betweenness"] = betweenness
            st.session_state["pagerank"] = pagerank

        st.success("Seed Selection Completed!")

    if "seed_results" in st.session_state:

        for name, seeds in st.session_state["seed_results"].items():
            st.subheader(name)
            st.write(seeds)

    st.header("4. Information Spread Simulation")

    probability = st.slider(
        "Activation Probability",
        0.01, 0.20, 0.05
    )

    runs = st.slider(
        "Number of Simulation Runs",
        1, 10, 5
    )

    if st.button("Run Information Spread Simulation"):

        if "seed_results" not in st.session_state:
            st.warning("First calculate influential users.")
        else:

            def independent_cascade(G, seeds, p, rng):

                active = set(seeds)
                newly_active = set(seeds)

                while newly_active:

                    next_active = set()

                    for node in newly_active:
                        for neighbor in G.neighbors(node):

                            if neighbor not in active:
                                if rng.random() < p:
                                    next_active.add(neighbor)

                    newly_active = next_active
                    active.update(newly_active)

                return len(active)

            spread_results = {}

            for name, seeds in st.session_state["seed_results"].items():

                total_spread = 0

                for i in range(runs):

                    rng = random.Random(42 + i)

                    total_spread += independent_cascade(
                        G, seeds, probability, rng
                    )

                spread_results[name] = round(
                    total_spread / runs, 2
                )

            st.session_state["spread_results"] = spread_results

            st.success("Simulation Completed!")

    if "spread_results" in st.session_state:

        st.header("5. Strategy Comparison")

        df = pd.DataFrame(
            list(st.session_state["spread_results"].items()),
            columns=["Strategy", "Average Information Spread"]
        )

        st.dataframe(df, use_container_width=True)

        fig, ax = plt.subplots(figsize=(10, 5))

        ax.bar(
            df["Strategy"],
            df["Average Information Spread"]
        )

        ax.set_title("Comparison of Seed Selection Strategies")
        ax.set_xlabel("Seed Selection Strategy")
        ax.set_ylabel("Average Information Spread")
        plt.xticks(rotation=15)

        st.pyplot(fig)
        plt.close(fig)

        best = df.loc[
            df["Average Information Spread"].idxmax()
        ]

        st.success(
            f"Best Strategy: {best['Strategy']}"
        )

    st.header("6. Project Conclusion")

    st.write("""
    This project analyzes the Facebook social network and identifies
    influential users using four seed selection strategies.

    The Independent Cascade Model is used to simulate information
    spreading through the network.

    Finally, different strategies are compared to identify which
    method achieves the highest average information spread.
    """)

else:
    st.info("Please upload your facebook_combined.txt dataset to start.")

    st.subheader("About This Project")
    st.write("""
    This web application performs Influence Maximization
    using Social Network Analysis techniques.
    """)

