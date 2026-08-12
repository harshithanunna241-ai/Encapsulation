/**
 * Temperature class demonstrating encapsulation with validation.
 * Temperature must be between -50 and 60 °C.
 */
public class Temperature {
    private double temp;

    public Temperature(double temp) {
        setTemperature(temp);
    }

    public void setTemperature(double temp) {
        if (temp >= -50 && temp <= 60) {
            this.temp = temp;
        } else {
            System.out.println("Temperature must be between -50 and 60.");
        }
    }

    public double getTemperature() {
        return temp;
    }

    public void displayTemperature() {
        System.out.println("Temperature: " + temp + " °C");
    }
}
