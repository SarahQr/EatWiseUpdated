import 'package:flutter/material.dart';
import 'image_result_screen.dart';

class ImageAnalysisScreen extends StatefulWidget {
  // 1. تعريف المتغير الذي سيتلقى الـ Token
  final String accessToken;

  const ImageAnalysisScreen({
    super.key, 
    required this.accessToken, // 2. إضافته كمتطلب في البناء
  });

  @override
  State<ImageAnalysisScreen> createState() => _ImageAnalysisScreenState();
}

class _ImageAnalysisScreenState extends State<ImageAnalysisScreen> {
  bool isAnalyzing = false;

  void _analyzeImage() async {
    setState(() => isAnalyzing = true);
    
    // محاكاة لعملية التحليل
    await Future.delayed(const Duration(seconds: 1));
    
    setState(() => isAnalyzing = false);
    
    // الانتقال لشاشة النتيجة
    // يمكنك هنا تمرير accessToken لصفحة النتائج إذا احتجتها لاحقاً للتحليل الحقيقي
    Navigator.push(
      context, 
      MaterialPageRoute(
        builder: (_) => const ImageResultScreen(),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text("Analyze Meal"),
        elevation: 0,
        backgroundColor: Colors.transparent,
        iconTheme: const IconThemeData(color: Colors.black),
      ),
      body: Center(
        child: isAnalyzing 
          ? Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                const CircularProgressIndicator(color: Color(0xFF4CAF50)),
                const SizedBox(height: 20),
                Text("Analyzing your meal...", style: TextStyle(color: Colors.grey[600])),
              ],
            )
          : Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                IconButton(
                  icon: const Icon(Icons.camera_alt, size: 100, color: Color(0xFF4CAF50)),
                  onPressed: _analyzeImage,
                ),
                const SizedBox(height: 20),
                const Text("Tap to analyze your meal"),
              ],
            ),
      ),
    );
  }
}