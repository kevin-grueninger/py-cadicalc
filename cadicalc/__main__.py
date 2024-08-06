import pandas as pd

if __name__ == "__main__":
    df = pd.read_excel(
        "../material/2024_04_03_ACRIBiS_KardioVaskularDS_AlleScores_V2.0.xlsx",
        # skiprows=1
    )
    df = df.replace(r"\s+|\n", " ", regex=True)
    labels = df.iloc[0, :]
    csv = df.iloc[:, 0:2].to_csv(index=False)
    # csv = " ".join(csv.replace("\t", " ").split())
    with open("parameters.csv", "w", encoding="utf-8") as file:
        file.write(csv)
