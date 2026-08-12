/**
 * Movie class demonstrating encapsulation for ratings (1–5).
 */
public class Movie {
    private int rating;

    public Movie(int rating) {
        setRating(rating);
    }

    public void setRating(int rating) {
        if (rating >= 1 && rating <= 5) {
            this.rating = rating;
        } else {
            System.out.println("Rating should be between 1 and 5.");
        }
    }

    public int getRating() {
        return rating;
    }

    public void displayRating() {
        System.out.println("Movie Rating: " + rating);
    }
}
