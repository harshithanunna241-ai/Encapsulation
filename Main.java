import java.util.Scanner;

class Product {
    double price;

    Product(double price) {
        this.price = price;
    }

    double calculatePrice() {
        return price;
    }
}

class Electronic extends Product {
    Electronic(double price) {
        super(price);
    }

    @Override
    double calculatePrice() {
        return price * 0.90;
    }
}

class Furniture extends Product {
    Furniture(double price) {
        super(price);
    }

    @Override
    double calculatePrice() {
        return price * 0.85;
    }
}

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);

        double electronicPrice = sc.nextDouble();
        double furniturePrice = sc.nextDouble();

        Product electronic = new Electronic(electronicPrice);
        Product furniture = new Furniture(furniturePrice);

        System.out.println("Electronic Price before Discount: " + electronic.price);
        System.out.println("Electronic Price after 10% Discount: " + electronic.calculatePrice());
        System.out.println("Furniture Price before Discount: " + furniture.price);
        System.out.println("Furniture Price after 15% Discount: " + furniture.calculatePrice());

        sc.close();
    }
}
