import nltk
from nltk.corpus import framenet as fn

nltk.download("framenet_v17")

semtypes = fn.semtypes()

print(f"Number of semantic types: {len(semtypes)}")

for st in semtypes:
    print("ID:", st.ID)
    print("Name:", st.name)
    print("Definition:", st.definition)
    print("Supertype:", getattr(st, "superType", None))
    print("-" * 60)