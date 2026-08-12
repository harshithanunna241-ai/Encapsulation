/**
 * Student class demonstrating encapsulation for name and subject marks.
 */
public class Student {
    private String name;
    private int pythonMarks;
    private int sqlMarks;
    private int statisticsMarks;

    public Student(String name, int pythonMarks, int sqlMarks, int statisticsMarks) {
        setName(name);
        updateMarks(pythonMarks, sqlMarks, statisticsMarks);
    }

    public void setName(String name) {
        if (name != null && !name.trim().isEmpty()) {
            this.name = name;
        } else {
            System.out.println("Name cannot be empty.");
        }
    }

    private boolean validMarks(int marks) {
        return marks >= 0 && marks <= 100;
    }

    public void updateMarks(int pythonMarks, int sqlMarks, int statisticsMarks) {
        if (validMarks(pythonMarks) && validMarks(sqlMarks) && validMarks(statisticsMarks)) {
            this.pythonMarks = pythonMarks;
            this.sqlMarks = sqlMarks;
            this.statisticsMarks = statisticsMarks;
        } else {
            System.out.println("Marks must be between 0 and 100.");
        }
    }

    public int calculateTotal() {
        return pythonMarks + sqlMarks + statisticsMarks;
    }

    public double calculatePercentage() {
        return calculateTotal() / 3.0;
    }

    public void displayResult() {
        System.out.println("Student Name: " + name);
        System.out.println("Python Marks: " + pythonMarks);
        System.out.println("SQL Marks: " + sqlMarks);
        System.out.println("Statistics Marks: " + statisticsMarks);
        System.out.println("Total Marks: " + calculateTotal());
        System.out.println("Percentage: " + calculatePercentage() + " %");
    }
}
