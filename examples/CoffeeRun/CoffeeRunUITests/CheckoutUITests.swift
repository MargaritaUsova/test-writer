import XCTest

final class CheckoutUITests: XCTestCase {
    private let app = XCUIApplication()

    private var reserve: XCUIElement { app.buttons["Забронировать на 5 минут"] }
    private var cancel: XCUIElement { app.buttons["Отменить бронь"] }

    private func openCheckout(accessibilityText: Bool = false) {
        continueAfterFailure = false
        app.launchArguments = ["-AppleLanguages", "(ru)", "-AppleLocale", "ru_RU"]
        if accessibilityText {
            app.launchArguments += ["-UIPreferredContentSizeCategoryName", "UICTContentSizeCategoryAccessibilityL"]
        }
        app.launch()
        if cancel.exists { cancel.tap() }
    }

    func testInitialOrderMatchesDesign() {
        openCheckout()
        let title = app.staticTexts["Капучино"]
        let unitPrice = app.staticTexts["240 ₽ за чашку"]
        let quantity = app.staticTexts["2 шт."]
        XCTAssertTrue(app.staticTexts["Coffee Run"].isHittable)
        XCTAssertTrue(title.isHittable)
        XCTAssertTrue(unitPrice.isHittable)
        XCTAssertTrue(app.staticTexts["Количество"].isHittable)
        XCTAssertTrue(quantity.isHittable)
        XCTAssertLessThan(title.frame.maxY, unitPrice.frame.minY)
        XCTAssertLessThan(app.buttons["Уменьшить количество"].frame.midX, quantity.frame.midX)
        XCTAssertGreaterThan(app.buttons["Увеличить количество"].frame.midX, quantity.frame.midX)

        let total = app.staticTexts["629 ₽"]
        XCTAssertTrue(app.staticTexts["Итого"].isHittable)
        XCTAssertTrue(total.isHittable)
        XCTAssertTrue(reserve.isHittable)
        XCTAssertLessThan(total.frame.maxX, reserve.frame.minX)
    }

    func testQuantityButtonsUpdateOrderAtBothLimits() {
        openCheckout()
        let minus = app.buttons["Уменьшить количество"]
        let plus = app.buttons["Увеличить количество"]
        minus.tap()
        XCTAssertTrue(app.staticTexts["1 шт."].exists)
        XCTAssertTrue(app.staticTexts["389 ₽"].isHittable)
        minus.tap()
        XCTAssertTrue(app.staticTexts["0 шт."].exists)
        XCTAssertFalse(minus.isEnabled)
        XCTAssertFalse(reserve.isEnabled)
        for _ in 0..<12 { plus.tap() }
        XCTAssertTrue(app.staticTexts["12 шт."].exists)
        XCTAssertFalse(plus.isEnabled)
        XCTAssertTrue(reserve.isEnabled)
        minus.tap()
        XCTAssertTrue(app.staticTexts["11 шт."].exists)
        XCTAssertTrue(plus.isEnabled)
    }

    func testPickupHidesDeliveryCardAndKeepsHeaderCity() {
        openCheckout()
        let weather = app.staticTexts["Погода для доставки"]
        let cities = app.staticTexts.matching(identifier: "Москва")
        let pickup = app.switches["Самовывоз"]
        XCTAssertTrue(weather.isHittable)
        XCTAssertEqual(cities.count, 2)
        pickup.tap()
        XCTAssertFalse(weather.exists)
        XCTAssertEqual(cities.count, 1)
        XCTAssertLessThan(cities.element.frame.midY, app.staticTexts["Капучино"].frame.minY)
        pickup.tap()
        XCTAssertTrue(weather.isHittable)
        XCTAssertEqual(cities.count, 2)
    }

    func testAccessibleTextKeepsTotalAndReservationPinnedWhileScrolling() {
        openCheckout(accessibilityText: true)
        let total = app.staticTexts["629 ₽"]
        let title = app.staticTexts["Капучино"]
        XCTAssertTrue(title.isHittable)
        XCTAssertTrue(total.isHittable)
        XCTAssertTrue(reserve.isHittable)
        XCTAssertLessThan(total.frame.maxY, reserve.frame.minY)
        let titleY = title.frame.midY
        let totalY = total.frame.midY
        let start = title.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5))
        start.press(forDuration: 0.05, thenDragTo: start.withOffset(CGVector(dx: 0, dy: -140)))
        XCTAssertLessThan(title.frame.midY, titleY)
        XCTAssertEqual(total.frame.midY, totalY, accuracy: 1)
        XCTAssertTrue(reserve.isHittable)
    }

    func testReservationPanelShowsCountdownAndReturnsToBooking() {
        openCheckout()
        reserve.tap()
        let countdown = app.staticTexts.matching(NSPredicate(format: "label MATCHES %@", "Осталось [0-5]:[0-5][0-9]")).firstMatch
        XCTAssertTrue(countdown.waitForExistence(timeout: 3))
        XCTAssertTrue(cancel.isHittable)
        cancel.tap()
        XCTAssertTrue(reserve.isHittable)
        XCTAssertFalse(countdown.exists)
    }
}
