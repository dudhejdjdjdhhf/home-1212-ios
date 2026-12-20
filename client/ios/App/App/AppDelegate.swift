import UIKit
import Capacitor

@UIApplicationMain
class AppDelegate: UIResponder, UIApplicationDelegate {

    var window: UIWindow?

    func application(_ application: UIApplication, didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
        // 全局禁用 WKWebView 的 inputAccessoryView (彻底干掉 ^ v ✓ 辅助横条)
        swizzleInputAccessoryView()
        return true
    }

    private func swizzleInputAccessoryView() {
        guard let targetClass = NSClassFromString("WKContentView") else { return }
        let originalMethod = class_getInstanceMethod(targetClass, #selector(getter: UIResponder.inputAccessoryView))
        let block: @convention(block) (AnyObject) -> AnyObject? = { _ in return nil }
        let newImp = imp_implementationWithBlock(block)
        if let originalMethod = originalMethod {
            method_setImplementation(originalMethod, newImp)
        } else {
            class_addMethod(targetClass, #selector(getter: UIResponder.inputAccessoryView), newImp, "@@:")
        }
    }
}
