import 'package:flutter/material.dart';

class AllergyNotificationsScreen extends StatelessWidget {
  const AllergyNotificationsScreen({super.key});

  @override
  Widget build(BuildContext context) {
    // هذه بيانات تجريبية (Mock Data) لمحاكاة التنبيهات
    final List<Map<String, String>> notifications = [
      {"title": "Peanut Allergy", "message": "High risk detected in recent scan."},
      {"title": "Dairy Update", "message": "New dairy-free alternatives added."},
    ];

    return Scaffold(
      backgroundColor: const Color(0xFFF9F9F9),
      appBar: AppBar(
        title: const Text("Allergy Notifications", style: TextStyle(color: Colors.black)),
        backgroundColor: Colors.transparent,
        elevation: 0,
        iconTheme: const IconThemeData(color: Colors.black),
      ),
      body: ListView.builder(
        padding: const EdgeInsets.all(20),
        itemCount: notifications.length,
        itemBuilder: (context, index) {
          final item = notifications[index];
          return Card(
            margin: const EdgeInsets.only(bottom: 15),
            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(15)),
            child: ListTile(
              leading: const Icon(Icons.warning_amber_rounded, color: Colors.orange),
              title: Text(item['title']!, style: const TextStyle(fontWeight: FontWeight.bold)),
              subtitle: Text(item['message']!),
              onTap: () {
                // يمكنك إضافة منطق عند الضغط على التنبيه
              },
            ),
          );
        },
      ),
    );
  }
}