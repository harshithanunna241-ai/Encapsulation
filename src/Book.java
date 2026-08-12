/**
 * Book class demonstrating encapsulation for library issue/return.
 */
public class Book {
    private String bookName;
    private int copies;

    public Book(String bookName, int copies) {
        setBookName(bookName);
        setCopies(copies);
    }

    public void setBookName(String bookName) {
        if (bookName != null && !bookName.trim().isEmpty()) {
            this.bookName = bookName;
        } else {
            System.out.println("Book name cannot be empty.");
        }
    }

    public void setCopies(int copies) {
        if (copies >= 0) {
            this.copies = copies;
        } else {
            System.out.println("Copies cannot be negative.");
        }
    }

    public void issueBook() {
        if (copies > 0) {
            copies--;
            System.out.println("Book issued successfully.");
        } else {
            System.out.println("No copies available.");
        }
    }

    public void returnBook() {
        copies++;
        System.out.println("Book returned successfully.");
    }

    public void displayBook() {
        System.out.println("Book Name: " + bookName);
        System.out.println("Available Copies: " + copies);
    }
}
