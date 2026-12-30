import 'dart:math' as math;

import 'package:collection/collection.dart';
import 'package:flet/flet.dart';
import 'package:google_mobile_ads/google_mobile_ads.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';

// Colors are parsed without a theme: Flet 1.1 moved ThemeData to another
// package, so naming it would not compile on every supported Flet version.
NativeTemplateTextStyle? _parseTextStyle(dynamic value) {
  if (value == null) return null;
  return NativeTemplateTextStyle(
    size: parseDouble(value["size"]),
    textColor: parseColor(value["color"], null),
    backgroundColor: parseColor(value["bgcolor"], null),
    style: NativeTemplateFontStyle.values.firstWhereOrNull(
      (e) => e.name == value["font_style"],
    ),
  );
}

/// Converts a Python `NativeAdTemplateStyle`.
NativeTemplateStyle parseNativeTemplateStyle(dynamic value) =>
    NativeTemplateStyle(
      templateType: value?["template_type"] == "small"
          ? TemplateType.small
          : TemplateType.medium,
      mainBackgroundColor: parseColor(value?["bgcolor"], null),
      cornerRadius: parseDouble(value?["corner_radius"]),
      callToActionTextStyle: _parseTextStyle(value?["call_to_action_text_style"]),
      primaryTextStyle: _parseTextStyle(value?["primary_text_style"]),
      secondaryTextStyle: _parseTextStyle(value?["secondary_text_style"]),
      tertiaryTextStyle: _parseTextStyle(value?["tertiary_text_style"]),
    );

/// Returns the height that a native template needs to show all of its content
/// in [width].
///
/// The iOS templates scale their image with the width and clip what doesn't
/// fit, while the Android ones have a fixed height.
double getNativeTemplateHeight(
  double width, {
  required bool isSmall,
  required TargetPlatform platform,
}) {
  final isIOS = platform == TargetPlatform.iOS;
  if (isSmall) {
    // A square image takes a quarter of the width.
    return isIOS ? math.max(100, (width / 4).ceilToDouble()) : 100;
  }
  // A 16:9 image, above rows that need 182 with a body text of three lines.
  return isIOS ? (width * 9 / 16).ceilToDouble() + 182 : 350;
}
