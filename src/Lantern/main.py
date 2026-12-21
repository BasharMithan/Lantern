from sentence_transformers import CrossEncoder


from Lantern.config import defaultModelsPath

# model = CrossEncoder('cross-encoder/ms-marco-MiniLM-L6-v2')

# model.save(str(modelPath))


modelPath = defaultModelsPath / "ms-marco-MiniLM-L6-v2"

model = CrossEncoder(str(modelPath))

scores = model.predict([
    ("How many people live in Berlin?", "Berlin had a population of 3,520,031 registered inhabitants in an area of 891.82 square kilometers."),
    ("How many people live in Berlin?", "Berlin is well known for its museums.")
])
print(scores)
# [ 8.607138 -4.320078]

ranks = model.rank(
    'How many calories in an egg',
    [
        'There are on average between 55 and 80 calories in an egg depending on its size.',
        'Egg whites are very low in calories, have no fat, no cholesterol, and are loaded with protein.',
        'Most of the calories in an egg come from the yellow yolk in the center.',
    ]
)

print(ranks)
