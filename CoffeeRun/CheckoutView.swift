import SwiftUI

@MainActor
final class CheckoutModel: ObservableObject {
    enum WeatherState {
        case idle, loading, loaded(DeliveryWeather.Current), failed
    }

    @Published var cups = 2
    @Published var promo = ""
    @Published var pickup = false
    @Published private(set) var weather: WeatherState = .idle
    @Published private(set) var secondsRemaining = 0

    private let pricing = CheckoutPricing()
    private let weatherService = WeatherService()
    private let reservations = ReservationStore()

    var price: PriceBreakdown {
        pricing.quote(cups: cups, promo: promo, pickup: pickup)
    }

    func refreshWeather() async {
        weather = .loading
        do {
            weather = .loaded(try await weatherService.current())
        } catch {
            weather = .failed
        }
    }

    func reserve() {
        guard cups > 0 else { return }
        reservations.start()
        updateCountdown()
    }

    func cancelReservation() {
        reservations.cancel()
        updateCountdown()
    }

    func updateCountdown() {
        secondsRemaining = reservations.secondsRemaining()
    }
}

struct CheckoutView: View {
    @StateObject private var model = CheckoutModel()
    private let timer = Timer.publish(every: 1, on: .main, in: .common).autoconnect()

    var body: some View {
        NavigationStack {
            Form {
                Section("Заказ") {
                    Stepper("Капучино · \(model.cups) шт.", value: $model.cups, in: 0...12)
                    TextField("Промокод", text: $model.promo)
                        .textInputAutocapitalization(.characters)
                        .autocorrectionDisabled()
                    Toggle("Самовывоз", isOn: $model.pickup)
                }

                Section("Стоимость") {
                    LabeledContent("Кофе", value: "\(model.price.subtotal) ₽")
                    LabeledContent("Скидка", value: "\(model.price.discount) ₽")
                    LabeledContent("Доставка", value: "\(model.price.delivery) ₽")
                    LabeledContent("Итого", value: "\(model.price.total) ₽")
                        .fontWeight(.semibold)
                }

                if !model.pickup {
                    Section("Погода для доставки · Москва") {
                        weatherRow
                    }
                }

                Section("Бронь") {
                    if model.secondsRemaining > 0 {
                        let minutes = model.secondsRemaining / 60
                        let seconds = model.secondsRemaining % 60
                        LabeledContent("Осталось", value: String(format: "%d:%02d", minutes, seconds))
                            .monospacedDigit()
                        Button("Отменить бронь", role: .destructive) {
                            model.cancelReservation()
                        }
                    } else {
                        Button("Забронировать на 5 минут") {
                            model.reserve()
                        }
                        .disabled(model.cups == 0)
                    }
                }
            }
            .navigationTitle("Coffee Run")
            .tint(.brown)
            .onAppear { model.updateCountdown() }
            .onReceive(timer) { _ in model.updateCountdown() }
        }
    }

    @ViewBuilder
    private var weatherRow: some View {
        switch model.weather {
        case .idle:
            weatherButton("Проверить погоду")
        case .loading:
            ProgressView("Загружаем прогноз")
        case .loaded(let current):
            LabeledContent("Температура", value: "\(current.temperature_2m.formatted()) °C")
            if current.precipitation > 0 {
                Label("Идут осадки", systemImage: "cloud.rain")
            }
            weatherButton("Обновить")
        case .failed:
            Text("Прогноз недоступен")
            weatherButton("Повторить")
        }
    }

    private func weatherButton(_ title: String) -> some View {
        Button(title) {
            Task { await model.refreshWeather() }
        }
    }
}
