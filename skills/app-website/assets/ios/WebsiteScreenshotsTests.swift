import XCTest

/// Captures the screenshots shown on the presentation website, once per website language.
///
/// Attachments are named `<language>-<state>`; `website/screenshots.py` exports them.
final class WebsiteScreenshotsTests: XCTestCase {
    /// Languages of the website that the app supports.
    private static let languages = ["en", "fr"]

    /// Stops at the first failure and sets the appearance that suits the website.
    override func setUp() async throws {
        continueAfterFailure = false
        await MainActor.run { XCUIDevice.shared.appearance = .dark }
    }

    /// Restores the light appearance of the simulator.
    override func tearDown() async throws {
        await MainActor.run { XCUIDevice.shared.appearance = .light }
    }

    /// Captures the main screen. Add one test per state listed in `site.json`.
    @MainActor
    func test_MainView_websiteScreenshot_onLaunch_shouldCaptureMainScreen() {
        for language in Self.languages {
            // Given
            let app = launchApp(language: language)

            // When: drive the app to the state, by accessibility identifier.

            // Then: wait for the element that proves the state, then for its animation.
            XCTAssertTrue(app.wait(for: .runningForeground, timeout: 10))
            attachScreenshot(named: "\(language)-main", app: app)
        }
    }

    /// Launches the app in the given language.
    /// - Parameter language: Language identifier, such as `fr`.
    /// - Returns: The running app.
    @MainActor
    private func launchApp(language: String) -> XCUIApplication {
        let app = XCUIApplication()
        app.launchArguments = ["-AppleLanguages", "(\(language))", "-AppleLocale", language]
        app.launch()
        return app
    }

    /// Attaches a full-resolution screenshot to the test result.
    /// - Parameters:
    ///   - name: Attachment name, `<language>-<state>`.
    ///   - app: App to capture.
    @MainActor
    private func attachScreenshot(named name: String, app: XCUIApplication) {
        let attachment = XCTAttachment(screenshot: app.screenshot(), quality: .original)
        attachment.name = name
        attachment.lifetime = .keepAlways
        add(attachment)
    }
}
