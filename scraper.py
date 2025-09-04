import pandas as pd
from google_play_scraper import Sort, reviews
import time
from datetime import datetime

def fetch_reviews(app_id, rating_filter=None, count=500, sort_option="newest", review_type=None):
    all_reviews = []
    sort_method = Sort.NEWEST if sort_option.lower() == 'newest' else Sort.MOST_RELEVANT

    if rating_filter is not None and not isinstance(rating_filter, list):
        rating_filter = [rating_filter]

    if review_type and review_type.lower() == 'positive':
        rating_filter = [4, 5]
    elif review_type and review_type.lower() == 'critical':
        rating_filter = [1, 2, 3]

    if rating_filter is None:
        result, continuation_token = reviews(
            app_id,
            lang='en',
            country='us',
            sort=sort_method,
            count=count
        )
        all_reviews.extend(result)
    else:
        for rating in rating_filter:
            try:
                result, continuation_token = reviews(
                    app_id,
                    lang='en',
                    country='us',
                    sort=sort_method,
                    count=count,
                    filter_score_with=rating
                )
                all_reviews.extend(result)
                time.sleep(2)
            except Exception as e:
                print(f"Error fetching {rating} star reviews: {str(e)}")

    return all_reviews

def reviews_to_excel(reviews_data, output_filename=None):
    df = pd.DataFrame(reviews_data)

    if not df.empty:
        column_mapping = {
            'reviewId': 'Review ID',
            'userName': 'User Name',
            'content': 'Review Content',
            'score': 'Rating',
            'thumbsUpCount': 'Thumbs Up',
            'reviewCreatedVersion': 'App Version',
            'at': 'Review Date',
            'replyContent': 'Developer Reply',
            'repliedAt': 'Reply Date'
        }
        df = df.rename(columns={col: column_mapping[col] for col in df.columns if col in column_mapping})

        if 'Review Date' in df.columns:
            df['Review Date'] = pd.to_datetime(df['Review Date']).dt.strftime('%Y-%m-%d %H:%M:%S')

        if 'Reply Date' in df.columns:
            df['Reply Date'] = pd.to_datetime(df['Reply Date']).dt.strftime('%Y-%m-%d %H:%M:%S')

    if output_filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f"playstore_reviews_{timestamp}.xlsx"

    df.to_excel(output_filename, index=False, engine='openpyxl')
    return output_filename
