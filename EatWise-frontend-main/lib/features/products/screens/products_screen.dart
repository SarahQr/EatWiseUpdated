import 'package:flutter/material.dart';
import '../models/product_model.dart';
import '../../meals/screens/curated_menu_screen.dart';
import 'dart:convert';
import 'package:http/http.dart' as http;

class ProductsScreen extends StatefulWidget {
  final String accessToken;

  const ProductsScreen({super.key, required this.accessToken});

  @override
  State<ProductsScreen> createState() => _ProductsScreenState();
}

class _ProductsScreenState extends State<ProductsScreen> {
  List<ProductModel> products = [];
  bool isLoading = true;

  final List<String> userAllergies = ["Peanuts", "Tree Nuts"];

  @override
  void initState() {
    super.initState();
    _loadProducts();
  }

  Future<void> _loadProducts() async {
    try {
      final response = await http.get(
        Uri.parse("http://127.0.0.1:8000/api/products/products/"),
        headers: {
          "Content-Type": "application/json",
        },
      );

      if (response.statusCode == 200) {
        final List<dynamic> data = json.decode(response.body);

        setState(() {
          products = data.map((item) {
            final nutrition = item;
            return ProductModel(
              id: item["id"] ?? 0,
              name: item["name"] ?? "",
              details: "${nutrition["calories"] ?? 0},${nutrition["protein"] ?? 0},${nutrition["carbs"] ?? 0},${nutrition["fat"] ?? 0}",
              imageUrl: "", 
              ingredients: [item["category"] ?? ""],
            );
          }).toList();
          isLoading = false;
        });
      } else {
        setState(() => isLoading = false);
      }
    } catch (e) {
      setState(() => isLoading = false);
    }
  }

  int get selectedCount => products.where((p) => p.isSelected).length;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFFF3F6F4),
      appBar: AppBar(
        backgroundColor: Colors.white,
        elevation: 0.5,
        centerTitle: true,
        leading: IconButton(
          icon: const Icon(Icons.arrow_back_ios, color: Colors.black, size: 20),
          onPressed: () => Navigator.pop(context),
        ),
        title: const Text(
          "My Basket",
          style: TextStyle(color: Colors.black, fontWeight: FontWeight.bold, fontSize: 18),
        ),
        actions: [
          _buildSuggestButton(),
        ],
      ),
      body: isLoading
          ? const Center(child: CircularProgressIndicator(color: Color(0xFF90C2A9)))
          : ListView.builder(
              padding: const EdgeInsets.all(16),
              itemCount: products.length,
              itemBuilder: (context, index) => _buildProductCard(products[index]),
            ),
    );
  }

  Widget _buildSuggestButton() {
    return Padding(
      padding: const EdgeInsets.only(right: 12, top: 8, bottom: 8),
      child: TextButton(
        style: TextButton.styleFrom(
          backgroundColor: selectedCount > 0 ? const Color(0xFF4CAF50) : Colors.grey[300],
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
          padding: const EdgeInsets.symmetric(horizontal: 16),
        ),
        onPressed: selectedCount > 0 ? () => _suggestMeal() : null,
        child: Text(
          "Suggest ($selectedCount)",
          style: const TextStyle(color: Colors.white, fontWeight: FontWeight.bold, fontSize: 13),
        ),
      ),
    );
  }

  Widget _buildProductCard(ProductModel product) {
    bool hasAllergy = product.ingredients.any((i) => userAllergies.contains(i));
    
    List<String> nutriData = product.details.split(',');
    String calories = nutriData.isNotEmpty ? nutriData[0] : "0";
    String protein = nutriData.length > 1 ? nutriData[1] : "0";
    String carbs = nutriData.length > 2 ? nutriData[2] : "0";
    String fat = nutriData.length > 3 ? nutriData[3] : "0";

    return GestureDetector(
      onTap: () {
        setState(() {
          product.isSelected = !product.isSelected;
        });
      },
      child: Container(
        margin: const EdgeInsets.only(bottom: 15),
        padding: const EdgeInsets.all(20), // زيادة الحشو للتناسب مع التصميم الجديد
        decoration: BoxDecoration(
          color: Colors.white,
          borderRadius: BorderRadius.circular(25),
          border: Border.all(
            color: product.isSelected ? const Color(0xFF90C2A9) : Colors.transparent,
            width: 2,
          ),
          boxShadow: [
            BoxShadow(color: Colors.black.withOpacity(0.04), blurRadius: 15, offset: const Offset(0, 8)),
          ],
        ),
        child: Row(
          children: [
            // أيقونة الاختيار
            Container(
              width: 44,
              height: 44,
              decoration: BoxDecoration(
                color: product.isSelected ? const Color(0xFF90C2A9).withOpacity(0.1) : const Color(0xFFF3F6F4),
                shape: BoxShape.circle,
              ),
              child: Icon(
                product.isSelected ? Icons.check_circle : Icons.add_circle_outline,
                color: product.isSelected ? const Color(0xFF4CAF50) : Colors.grey[400],
              ),
            ),
            const SizedBox(width: 15),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Expanded(
                        child: Text(
                          product.name,
                          style: TextStyle(
                            fontWeight: FontWeight.bold,
                            fontSize: 17,
                            color: hasAllergy ? Colors.red[700] : Colors.black87,
                          ),
                        ),
                      ),
                      if (hasAllergy)
                        Container(
                          padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                          decoration: BoxDecoration(
                            color: Colors.red[50],
                            borderRadius: BorderRadius.circular(8),
                          ),
                          child: Text(
                            "ALLERGY",
                            style: TextStyle(color: Colors.red[700], fontSize: 10, fontWeight: FontWeight.bold),
                          ),
                        ),
                    ],
                  ),
                  const SizedBox(height: 15),
                  // الماكروز بالتنسيق العمودي الجديد
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      _buildMacroInfo(calories, "kcal", const Color(0xFF4CAF50)),
                      _buildMacroInfo("${protein}g", "Protein", const Color(0xFF90C2A9)),
                      _buildMacroInfo("${carbs}g", "Carbs", const Color(0xFFFBD49B)),
                      _buildMacroInfo("${fat}g", "Fat", const Color(0xFF9CEBFE)),
                    ],
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  // الدالة المطلوبة بنفس التنسيق والألوان
  Widget _buildMacroInfo(String value, String label, Color color) {
    return Column(
      children: [
        Text(
          value, 
          style: TextStyle(fontWeight: FontWeight.w900, fontSize: 14, color: color)
        ),
        const SizedBox(height: 4),
        Text(
          label, 
          style: const TextStyle(color: Colors.grey, fontSize: 10, fontWeight: FontWeight.w600)
        ),
      ],
    );
  }

  void _suggestMeal() {
    final selectedProducts = products.where((p) => p.isSelected).toList();
    if (selectedProducts.isEmpty) return;
    final ids = selectedProducts.map((p) => p.id).toList();

    Navigator.push(
      context,
      MaterialPageRoute(
        builder: (_) => CuratedMenuScreen(
          selectedProductIds: ids,
          accessToken: widget.accessToken,
        ),
      ),
    );
  }
}