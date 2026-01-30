from flask import Flask, render_template, request
import pickle
import numpy as np

# Load models
popular_df = pickle.load(open('model/popular.pkl', 'rb'))
pt = pickle.load(open('model/pt.pkl', 'rb'))
books = pickle.load(open('model/books.pkl', 'rb'))
similarity_scores = pickle.load(open('model/similarity_scores.pkl', 'rb'))

app = Flask(__name__)


@app.route('/')
def index():
    return render_template(
        'index.html',
        book_name=list(popular_df['Book-Title'].values),
        author=list(popular_df['Book-Author'].values),
        image=list(popular_df['Image-URL-M'].values),
        votes=list(popular_df['num_ratings'].values),
        rating=[round(r, 2) for r in popular_df['avg_rating'].values]
    )


@app.route('/recommend')
def recommend_ui():
    return render_template('recommend.html')


@app.route('/recommend_books', methods=['POST'])
def recommend():
    user_input = request.form.get('user_input')

    # Safety check
    if user_input not in pt.index:
        return render_template(
            'recommend.html',
            error="❌ Book not found. Please enter an exact book title."
        )

    index = np.where(pt.index == user_input)[0][0]
    similar_items = sorted(
        list(enumerate(similarity_scores[index])),
        key=lambda x: x[1],
        reverse=True
    )[1:5]

    data = []
    for i in similar_items:
        temp_df = books[books['Book-Title'] == pt.index[i[0]]]

        item = [
            temp_df.iloc[0]['Book-Title'],
            temp_df.iloc[0]['Book-Author'],
            temp_df.iloc[0]['Image-URL-M']
        ]
        data.append(item)

    return render_template('recommend.html', data=data)
@app.route('/autocomplete')
def autocomplete():
    query = request.args.get('q', '').lower()

    if not query:
        return jsonify([])

    matches = [
        title for title in pt.index
        if query in title.lower()
    ][:10]   # limit suggestions

    return jsonify(matches)



if __name__ == '__main__':
    app.run(debug=True)
