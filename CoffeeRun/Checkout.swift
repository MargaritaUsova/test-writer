import Foundation

struct PriceBreakdown: Equatable {
    let subtotal: Int
    let discount: Int
    let delivery: Int

    var total: Int { subtotal - discount + delivery }
}

struct CheckoutPricing {
    // All amounts are in whole rubles.
    func quote(cups: Int, promo: String, pickup: Bool) -> PriceBreakdown {
        let subtotal = max(0, cups) * 240
        let code = promo.trimmingCharacters(in: .whitespacesAndNewlines).uppercased()
        let discount: Int
        switch code {
        case "FIRST" where subtotal >= 480:
            discount = min(subtotal / 5, 200)
        case "TEAM" where cups >= 4:
            discount = 150
        default:
            discount = 0
        }
        let discounted = subtotal - discount
        let delivery = pickup || subtotal == 0 || discounted >= 900 ? 0 : 149
        return PriceBreakdown(subtotal: subtotal, discount: discount, delivery: delivery)
    }
}

struct DeliveryWeather: Decodable {
    struct Current: Decodable {
        let temperature_2m: Double
        let precipitation: Double
    }

    let current: Current
}

struct WeatherService {
    func current() async throws -> DeliveryWeather.Current {
        let url = URL(string: "https://api.open-meteo.com/v1/forecast?latitude=55.75&longitude=37.62&current=temperature_2m,precipitation")!
        let (data, response) = try await URLSession.shared.data(from: url)
        guard let http = response as? HTTPURLResponse, (200..<300).contains(http.statusCode) else {
            throw URLError(.badServerResponse)
        }
        return try JSONDecoder().decode(DeliveryWeather.self, from: data).current
    }
}

struct ReservationStore {
    private let key = "coffeeRun.reservationExpiry"

    func start() {
        let deadline = Date().addingTimeInterval(5 * 60)
        UserDefaults.standard.set(deadline, forKey: key)
    }

    func secondsRemaining() -> Int {
        guard let deadline = UserDefaults.standard.object(forKey: key) as? Date else { return 0 }
        return max(0, Int(ceil(deadline.timeIntervalSinceNow)))
    }

    func cancel() {
        UserDefaults.standard.removeObject(forKey: key)
    }
}
