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

    @ScaledMetric private var headingSize = 46.0
    @Environment(\.dynamicTypeSize) private var typeSize
    private let ink = Color(red: 0.19, green: 0.18, blue: 0.22)
    private let accent = Color(red: 0.28, green: 0.25, blue: 0.63)
    private let gradient = LinearGradient(
        colors: [Color(red: 0.92, green: 0.93, blue: 0.98),
                 Color(red: 0.91, green: 0.85, blue: 0.99),
                 Color(red: 0.97, green: 0.93, blue: 0.95),
                 Color(red: 0.96, green: 0.72, blue: 0.82)],
        startPoint: .topLeading, endPoint: .bottomTrailing
    )

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 0) {
                HStack {
                    Text("Coffee Run").font(.system(.title2, design: .serif))
                    Spacer()
                    Text("Москва").font(.subheadline)
                }
                .padding(.horizontal, 4)
                .padding(.top, 16)

                Text("Капучино")
                    .font(.system(size: headingSize, design: .serif))
                    .accessibilityAddTraits(.isHeader)
                    .padding(.top, 34)
                Text("\(CheckoutPricing().quote(cups: 1, promo: "", pickup: true).subtotal) ₽ за чашку")
                    .foregroundStyle(.secondary)
                    .padding(.top, 2)

                VStack(spacing: 12) {
                    VStack(spacing: 12) {
                        Text("Количество").font(.headline).foregroundStyle(.white)
                        HStack {
                            quantityButton("minus", title: "Уменьшить количество", change: -1)
                            Spacer()
                            Text("\(model.cups) шт.")
                                .font(.system(.title2, design: .serif))
                                .monospacedDigit()
                            Spacer()
                            quantityButton("plus", title: "Увеличить количество", change: 1)
                        }
                        .padding(.horizontal, 6)
                        .padding(.vertical, 4)
                        .frame(maxWidth: 250)
                        .background(.white.opacity(0.84), in: Capsule())
                    }
                    .padding(.vertical, 24)

                    VStack(spacing: 0) {
                        TextField("Промокод", text: $model.promo)
                            .textInputAutocapitalization(.characters)
                            .autocorrectionDisabled()
                            .frame(minHeight: 44)
                        Divider()
                        Toggle("Самовывоз", isOn: $model.pickup)
                            .frame(minHeight: 44)
                    }
                    .glassCard()

                    if !model.pickup {
                        VStack(alignment: .leading, spacing: 6) {
                            Text("Погода для доставки").font(.system(.title3, design: .serif))
                            ViewThatFits(in: .horizontal) {
                                HStack { Text("Москва"); Spacer(); weatherRow }
                                VStack(alignment: .leading) { Text("Москва"); weatherRow }
                            }
                            .font(.subheadline)
                        }
                        .glassCard()
                    }

                    VStack(alignment: .leading, spacing: 7) {
                        Text("Стоимость").font(.system(.title2, design: .serif))
                        LabeledContent("Кофе", value: "\(model.price.subtotal) ₽")
                        LabeledContent("Скидка", value: "\(model.price.discount) ₽")
                        LabeledContent("Доставка", value: "\(model.price.delivery) ₽")
                    }
                    .glassCard()
                }
                .background(alignment: .top) {
                    Capsule()
                        .fill(RadialGradient(colors: [
                            Color(red: 0.37, green: 0.42, blue: 0.80),
                            Color(red: 0.54, green: 0.52, blue: 0.80),
                            Color(red: 0.86, green: 0.68, blue: 0.80),
                            .clear
                        ], center: UnitPoint(x: 0.44, y: 0.28), startRadius: 40, endRadius: 280))
                        .padding(.horizontal, 16)
                        .accessibilityHidden(true)
                }
                .padding(.top, 18)
            }
            .padding(.horizontal, 20)
            .padding(.bottom, 12)
        }
        .scrollDismissesKeyboard(.interactively)
        .safeAreaInset(edge: .bottom) {
            let layout = typeSize.isAccessibilitySize ? AnyLayout(VStackLayout(alignment: .leading)) : AnyLayout(HStackLayout())
            layout {
                VStack(alignment: .leading) {
                    Text("Итого").font(.caption)
                    Text("\(model.price.total) ₽").font(.system(.title2, design: .serif))
                }
                Spacer(minLength: 4)
                VStack(spacing: 2) {
                    if model.secondsRemaining > 0 {
                        Text(String(format: "Осталось %d:%02d", model.secondsRemaining / 60, model.secondsRemaining % 60))
                            .font(.caption).monospacedDigit()
                        Button("Отменить бронь", role: .destructive) { model.cancelReservation() }
                    } else {
                        Button("Забронировать на 5 минут") { model.reserve() }
                            .disabled(model.cups == 0)
                    }
                }
                .buttonStyle(ReservationButtonStyle())
            }
            .padding(9)
            .padding(.leading, 14)
            .background(.white.opacity(0.86), in: RoundedRectangle(cornerRadius: 36))
            .padding(.horizontal, 16)
            .padding(.vertical, 4)
        }
        .background(gradient.ignoresSafeArea())
        .foregroundStyle(ink)
        .tint(accent)
        .preferredColorScheme(.light)
        .onAppear { model.updateCountdown() }
        .onReceive(timer) { _ in model.updateCountdown() }
    }

    private func quantityButton(_ symbol: String, title: String, change: Int) -> some View {
        Button {
            model.cups += change
        } label: {
            Image(systemName: symbol).frame(width: 44, height: 44)
        }
        .accessibilityLabel(title)
        .disabled(!(0...12).contains(model.cups + change))
    }

    @ViewBuilder private var weatherRow: some View {
        switch model.weather {
        case .idle: weatherButton("Проверить погоду")
        case .loading: ProgressView("Загружаем прогноз")
        case .loaded(let current):
            VStack(alignment: .leading) {
                Text("Температура: \(current.temperature_2m.formatted()) °C")
                if current.precipitation > 0 { Label("Идут осадки", systemImage: "cloud.rain") }
                weatherButton("Обновить")
            }
        case .failed:
            VStack(alignment: .leading) {
                Text("Прогноз недоступен")
                weatherButton("Повторить")
            }
        }
    }

    private func weatherButton(_ title: String) -> some View {
        Button(title) { Task { await model.refreshWeather() } }
            .frame(minHeight: 44)
    }
}

private extension View {
    func glassCard() -> some View {
        padding(.horizontal, 20)
            .padding(.vertical, 13)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(.white.opacity(0.76), in: RoundedRectangle(cornerRadius: 27))
            .overlay { RoundedRectangle(cornerRadius: 27).stroke(.white.opacity(0.72), lineWidth: 1) }
    }
}

private struct ReservationButtonStyle: ButtonStyle {
    @Environment(\.isEnabled) private var isEnabled

    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .font(.subheadline.weight(.medium))
            .multilineTextAlignment(.center)
            .padding(.horizontal, 16)
            .frame(minHeight: 48)
            .foregroundStyle(.white)
            .background(Color(red: 0.19, green: 0.18, blue: 0.22), in: Capsule())
            .opacity(isEnabled ? (configuration.isPressed ? 0.8 : 1) : 0.45)
    }
}
