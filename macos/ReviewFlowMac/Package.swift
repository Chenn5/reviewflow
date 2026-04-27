// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "ReviewFlowMac",
    platforms: [
        .macOS(.v13)
    ],
    products: [
        .executable(name: "ReviewFlowMac", targets: ["ReviewFlowMac"])
    ],
    targets: [
        .executableTarget(
            name: "ReviewFlowMac",
            resources: [
                .process("Resources")
            ]
        )
    ]
)
