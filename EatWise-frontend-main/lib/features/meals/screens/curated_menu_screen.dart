import 'package:flutter/material.dart';
import 'dart:convert';
import 'package:http/http.dart' as http;
import 'meal_details_screen.dart';
import '../../dashboard/models/food_model.dart';

class CuratedMenuScreen extends StatefulWidget {
  final List<int> selectedProductIds;
  final String accessToken;

  const CuratedMenuScreen({
    super.key,
    required this.selectedProductIds,
    required this.accessToken,
  });

  @override
  State<CuratedMenuScreen> createState() => _CuratedMenuScreenState();
}

class _CuratedMenuScreenState extends State<CuratedMenuScreen> {
  List<dynamic> suggestedMeals = [];
  bool isLoading = true;

  @override
  void initState() {
    super.initState();
    _loadRecipes();
  }

  Future<void> _loadRecipes() async {
    final String baseUrl = "http://127.0.0.1:8000"; 
    final String ids = widget.selectedProductIds.join(',');

    try {
      final response = await http.get(
        Uri.parse("$baseUrl/api/meals/recommendations/?ids=$ids"),
        headers: {
          "Authorization": "Bearer ${widget.accessToken}",
          "Content-Type": "application/json",
        },
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        setState(() {
          suggestedMeals = data["recommended_recipes"] ?? [];
          isLoading = false;
        });
      } else {
        setState(() => isLoading = false);
      }
    } catch (e) {
      setState(() => isLoading = false);
    }
  }

  Future<void> _saveRecipeToMyMeals(dynamic meal) async {
    final String baseUrl = "http://127.0.0.1:8000";
    try {
      final response = await http.post(
        Uri.parse("$baseUrl/api/meals/save/"),
        headers: {
          "Authorization": "Bearer ${widget.accessToken}",
          "Content-Type": "application/json",
        },
        body: jsonEncode({
          "recipe_name": meal['recipe'] ?? meal['name'],
          "calories": meal['calories_estimate'] ?? meal['calories'],
          "protein": meal['protein'],
          "carbs": meal['carbs'],
          "fat": meal['fat'],
          "image_url": meal['image'] ?? "", 
          "instructions": meal['instructions'] ?? "Check details for full instructions",
        }),
      );

      if (response.statusCode == 200 || response.statusCode == 201) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text("Recipe added to My Meals! ✅"), 
            backgroundColor: Color(0xFF4CAF50),
            behavior: SnackBarBehavior.floating,
          ),
        );
      }
    } catch (e) {
      debugPrint("Save error: $e");
    }
  }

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
        title: const Text("EatWise Suggestions", 
          style: TextStyle(color: Colors.black, fontWeight: FontWeight.bold, fontSize: 18)),
      ),
      body: isLoading
          ? const Center(child: CircularProgressIndicator(color: Color(0xFF4CAF50)))
          : suggestedMeals.isEmpty
              ? const Center(child: Text("No recipes found for these items."))
              : ListView.builder(
                  padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 15),
                  itemCount: suggestedMeals.length,
                  itemBuilder: (context, index) => _buildModernMealCard(suggestedMeals[index]),
                ),
    );
  }

  Widget _buildModernMealCard(dynamic meal) {
    return Container(
      margin: const EdgeInsets.only(bottom: 20),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(25),
        boxShadow: [
          BoxShadow(color: Colors.black.withOpacity(0.04), blurRadius: 15, offset: const Offset(0, 8)),
        ],
      ),
      child: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Expanded(
                  child: Text(
                    meal['recipe'] ?? meal['name'] ?? 'Healthy Meal',
                    style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                  ),
                ),
                GestureDetector(
                  onTap: () => _saveRecipeToMyMeals(meal),
                  child: Container(
                    padding: const EdgeInsets.all(10),
                    decoration: BoxDecoration(
                      color: const Color(0xFFE8F5E9),
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: const Icon(Icons.bookmark_add_outlined, color: Color(0xFF4CAF50), size: 22),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 20),
            
            // الماكروز بالتنسيق المعتمد الأول (أرقام وقيم ملونة)
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                _buildMacroInfo("${meal['calories_estimate'] ?? meal['calories']}", "kcal", const Color(0xFF4CAF50)),
                _buildMacroInfo("${meal['protein']}g", "Protein", const Color(0xFF90C2A9)),
                _buildMacroInfo("${meal['carbs']}g", "Carbs", const Color(0xFFFBD49B)),
                _buildMacroInfo("${meal['fat']}g", "Fat", const Color(0xFF9CEBFE)),
              ],
            ),
            
            const Padding(
              padding: EdgeInsets.symmetric(vertical: 18),
              child: Divider(height: 1, color: Color(0xFFEEEEEE)),
            ),
            
            Text(
              "Custom recipe based on your pantry. Balanced and ready in no time.",
              style: TextStyle(color: Colors.grey[600], fontSize: 13, height: 1.5),
            ),
            const SizedBox(height: 20),
            
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: () {
                  final food = FoodModel.fromJson(meal);
                  Navigator.push(
                    context,
                    MaterialPageRoute(
                      builder: (_) => MealDetailsScreen(meal: food, accessToken: widget.accessToken),
                    ),
                  );
                },
                style: ElevatedButton.styleFrom(
                  backgroundColor: const Color(0xFFF3F6F4),
                  foregroundColor: const Color(0xFF4CAF50),
                  elevation: 0,
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(15)),
                  padding: const EdgeInsets.symmetric(vertical: 14),
                ),
                child: const Text("View Full Details", style: TextStyle(fontWeight: FontWeight.bold)),
              ),
            ),
          ],
        ),
      ),
    );
  }

  // دالة الماكروز بالتنسيق الأول
  Widget _buildMacroInfo(String value, String label, Color color) {
    return Column(
      children: [
        Text(
          value, 
          style: TextStyle(fontWeight: FontWeight.w900, fontSize: 15, color: color)
        ),
        const SizedBox(height: 4),
        Text(
          label, 
          style: const TextStyle(color: Colors.grey, fontSize: 11, fontWeight: FontWeight.w600)
        ),
      ],
    );
  }
}