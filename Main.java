import java.util.Scanner;

class Mobile {
    void showDetails() {
        System.out.println("Generic Mobile");
    }
}

class SmartPhone extends Mobile {
    String os;

    SmartPhone(String os) {
        this.os = os;
    }

    @Override
    void showDetails() {
        System.out.println("Operating System: " + os);
    }
}

class FeaturePhone extends Mobile {
    @Override
    void showDetails() {
        System.out.println("Features: Call, SMS, FM Radio");
    }
}

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        Mobile mobile = null;

        System.out.println("Enter choice: ");
        int choice = sc.nextInt();
        sc.nextLine(); // consume newline

        switch (choice) {
            case 1:
                mobile = new Mobile();
                break;
            case 2:
                System.out.print("Enter OS (Android/iOS): ");
                String os = sc.nextLine().trim();
                mobile = new SmartPhone(os);
                break;
            case 3:
                mobile = new FeaturePhone();
                break;
            default:
                System.out.println("Invalid Choice");
        }

        if (mobile != null) {
            mobile.showDetails();
        }

        sc.close();
    }
}
