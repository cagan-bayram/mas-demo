from model import ForageModel
import pandas as pd

if __name__ == "__main__":
    runs = []
    for seed in range(5):
        m = ForageModel(N=12, seed=seed)
        for _ in range(200):
            m.step()
        df = m.datacollector.get_model_vars_dataframe()
        df["seed"] = seed
        df["step"] = range(len(df))
        runs.append(df)
    out = pd.concat(runs, ignore_index=True)
    out.to_csv("results.csv", index=False)
    print("Saved results.csv")
