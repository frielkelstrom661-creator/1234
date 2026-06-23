import 'package:flutter/material.dart';
import 'screens/desktop_dashboard.dart';
import 'screens/mobile_operations.dart';

void main() {
  runApp(const MedSnabApp());
}

class MedSnabApp extends StatelessWidget {
  const MedSnabApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Склад МедСнаб',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.blue),
        useMaterial3: true,
      ),
      home: const ResponsiveLayout(),
    );
  }
}

class ResponsiveLayout extends StatelessWidget {
  const ResponsiveLayout({super.key});

  @override
  Widget build(BuildContext context) {
    return LayoutBuilder(
      builder: (context, constraints) {
        // If width is larger than 600, show desktop layout
        if (constraints.maxWidth > 800) {
          return const DesktopDashboard();
        } else {
          return const MobileOperations();
        }
      },
    );
  }
}
