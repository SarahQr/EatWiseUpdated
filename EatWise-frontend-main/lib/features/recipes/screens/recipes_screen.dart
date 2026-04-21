import 'package:flutter/material.dart';

class ProductsScreen extends StatefulWidget {
  const ProductsScreen({super.key});

  @override
  State<ProductsScreen> createState() => _ProductsScreenState();
}

class _ProductsScreenState extends State<ProductsScreen> {
  bool isLoading = true;
  List<Map<String, String>> products = [];

  @override
  void initState() {
    super.initState();
    _loadProducts();
  }

  Future<void> _loadProducts() async {
    // لاحقًا هذا مكان استدعاء API السيرفر
    await Future.delayed(const Duration(seconds: 1)); // محاكاة
    setState(() {
      products = [
        {"name": "Apple", "kcal": "52 kcal", "icon": "🍎"},
        {"name": "Greek Yogurt", "kcal": "150 kcal", "icon": "🥣"},
        {"name": "Almonds", "kcal": "160 kcal", "icon": "🥜"},
      ];
      isLoading = false;
    });
  }

  @override
  Widget build(BuildContext context) {
    const Color backgroundColor = Color(0xFFF3F6F4);
    const Color primaryGreen = Color(0xFF4CAF50);

    return Scaffold(
      backgroundColor: backgroundColor,
      appBar: AppBar(
        title: const Text("Products"),
        centerTitle: true,
        backgroundColor: primaryGreen,
      ),
      body: isLoading
          ? const Center(child: CircularProgressIndicator())
          : ListView.builder(
              padding: const EdgeInsets.all(15),
              itemCount: products.length,
              itemBuilder: (context, index) {
                final product = products[index];
                return Card(
                  elevation: 0,
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(15)),
                  margin: const EdgeInsets.only(bottom: 12),
                  child: ListTile(
                    leading: Text(product['icon']!, style: const TextStyle(fontSize: 25)),
                    title: Text(product['name']!, style: const TextStyle(fontWeight: FontWeight.bold)),
                    subtitle: Text(product['kcal']!),
                    trailing: Icon(Icons.add_circle_outline, color: primaryGreen),
                  ),
                );
              },
            ),
    );
  }
}