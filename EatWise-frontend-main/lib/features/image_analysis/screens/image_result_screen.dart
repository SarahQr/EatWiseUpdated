import 'package:flutter/material.dart';

class ImageResultScreen extends StatelessWidget {
  const ImageResultScreen({super.key});

  @override
  Widget build(BuildContext context) {
    // بيانات الوجبة الوهمية
    final Map<String, dynamic> mockData = {
      'name': 'Grilled Salmon & Quinoa',
      'kcal': 485,
      'protein': 34,
      'carbs': 42,
      'fat': 20,
    };

    return Scaffold(
      appBar: AppBar(title: const Text("Analysis Complete")),
      body: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          children: [
            Image.network('https://via.placeholder.com/600', height: 200),
            Text(mockData['name'], style: const TextStyle(fontSize: 22, fontWeight: FontWeight.bold)),
            Text("${mockData['kcal']} kcal", style: const TextStyle(fontSize: 20, color: Colors.green)),
            const SizedBox(height: 20),
            // عرض الماكروز
            Row(mainAxisAlignment: MainAxisAlignment.spaceEvenly, children: [
              _macroItem("Protein", "${mockData['protein']}g"),
              _macroItem("Carbs", "${mockData['carbs']}g"),
              _macroItem("Fat", "${mockData['fat']}g"),
            ]),
            const Spacer(),
            ElevatedButton(
              onPressed: () {
                // هنا مستقبلاً ستضيف كود الحفظ في MealService
                print("Saved to Meals!");
              },
              child: const Text("Save Meal"),
            ),
          ],
        ),
      ),
    );
  }

  Widget _macroItem(String label, String value) => Column(children: [Text(label), Text(value, style: const TextStyle(fontWeight: FontWeight.bold))]);
}