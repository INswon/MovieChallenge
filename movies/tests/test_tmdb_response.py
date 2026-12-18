from unittest.mock import patch, Mock
from django.test import SimpleTestCase
from movies.services import TmdbMovieService

class TmdbMovieServiceTests(SimpleTestCase):

    def setUp(self):
        self.service = TmdbMovieService()

    # APIレスポンスから映画情報を取得し、正しく整形できることを検証[ステータス: 200]
    @patch(
        "movies.services.TmdbMovieService._genre_map",
        return_value={
            18: "ドラマ",
            10749: "ロマンス"
        }
    )
    @patch("movies.services.requests.get")
    def test_discover_top5_returns_formatted_movies_on_http_200(
        self, mock_get, mock_genre_map
    ):
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "results": [
                {
                    "id": 1,
                    "title": "テスト映画",
                    "overview": "テスト映画説明",
                    "poster_path": "/test.jpg",
                    "genre_ids": [18, 10749],
                    "vote_average": 8.0
                }
            ]
        }

        mock_get.return_value = mock_response

        actual_movies = self.service.discover_top5()
        
        self.assertEqual(len(actual_movies), 1)
        self.assertEqual(actual_movies[0]["id"], 1)
        self.assertEqual(actual_movies[0]["title"], "テスト映画")
        self.assertEqual(actual_movies[0]["overview"], "テスト映画説明")
        self.assertEqual(
            actual_movies[0]["poster_url"],
            "https://image.tmdb.org/t/p/w342/test.jpg"
        )
        self.assertEqual(
            actual_movies[0]["genres"],
            ["ドラマ", "ロマンス"]
        )
        self.assertEqual(actual_movies[0]["rating"], 4.0)

    