/**
 * Main program demonstrating Java classes and objects with encapsulation.
 * Based on the Encapsulation Task examples (Temperature, Movie, Student, etc.).
 */
public class Main {
    public static void main(String[] args) {
        System.out.println("=== Temperature ===");
        Temperature t1 = new Temperature(25);
        t1.displayTemperature();
        t1.setTemperature(40);
        t1.displayTemperature();
        t1.setTemperature(70); // invalid

        System.out.println("\n=== Movie ===");
        Movie m1 = new Movie(4);
        m1.displayRating();
        m1.setRating(5);
        m1.displayRating();
        m1.setRating(6); // invalid

        System.out.println("\n=== Student ===");
        Student s1 = new Student("Harshitha", 85, 90, 88);
        s1.displayResult();

        System.out.println("\n=== Bank Account ===");
        BankAccount b1 = new BankAccount("Harshitha", 10000);
        b1.checkBalance();
        b1.deposit(2000);
        b1.withdraw(5000);
        b1.checkBalance();

        System.out.println("\n=== Book ===");
        Book book = new Book("Python Basics", 3);
        book.displayBook();
        book.issueBook();
        book.displayBook();
        book.returnBook();
        book.displayBook();
    }
}
