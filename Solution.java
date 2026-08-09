import java.util.Scanner;

class Mobile {
    private String brand;
    private int ramSize;
    private double price;

    public void setBrand(String brand) {
        this.brand = brand;
    }

    public String getBrand() {
        return brand;
    }

    public boolean setRamSize(int ramSize) {
        if (ramSize > 0) {
            this.ramSize = ramSize;
            return true;
        }
        System.out.println("Error: RAM size must be greater than 0.");
        return false;
    }

    public int getRamSize() {
        return ramSize;
    }

    public boolean setPrice(double price) {
        if (price > 0) {
            this.price = price;
            return true;
        }
        System.out.println("Error: Price must be greater than 0.");
        return false;
    }

    public double getPrice() {
        return price;
    }

    public void display() {
        System.out.println("Brand: " + brand);
        System.out.println("RAM Size: " + ramSize + " GB");
        System.out.println("Price: " + price);
    }
}

public class Solution {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        String brand = sc.nextLine();
        int ramSize = sc.nextInt();
        double price = sc.nextDouble();

        Mobile mobile = new Mobile();
        mobile.setBrand(brand);
        boolean validRam = mobile.setRamSize(ramSize);
        boolean validPrice = mobile.setPrice(price);

        // Only display details when all validations pass
        if (validRam && validPrice) {
            mobile.display();
        }
        sc.close();
    }
}
