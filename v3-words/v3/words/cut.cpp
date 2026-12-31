#include <algorithm>
#include <array>
#include <cairo.h>
#include <cstdint>
#include <iostream>
#include <sstream>
#include <vector>
using namespace std;
// Matte paths follow the supplied art in its native pixel coordinates. Flood
// only the neutral paper around the ink and between isolated locks of hair.
struct Matte {
  cairo_surface_t *image;
  cairo_t *pen;
  int w, h;
  uint32_t *pixels;
  Matte(string name) {
    auto source = cairo_image_surface_create_from_png(
        ("out/cast/" + name + "-src.png").c_str());
    w = cairo_image_surface_get_width(source);
    h = cairo_image_surface_get_height(source);
    if (!w || !h)
      throw runtime_error(name);
    image = cairo_image_surface_create(CAIRO_FORMAT_ARGB32, w, h);
    pen = cairo_create(image);
    cairo_set_source_surface(pen, source, 0, 0);
    cairo_paint(pen);
    cairo_surface_destroy(source);
    pixels = reinterpret_cast<uint32_t *>(cairo_image_surface_get_data(image));
  }
  void path(const string &coords) {
    istringstream input(coords);
    double x, y;
    while (input >> x >> y)
      cairo_line_to(pen, x, y);
    cairo_close_path(pen);
  }
  void erase(const string &coords, bool outside = false) {
    cairo_save(pen);
    if (outside)
      cairo_rectangle(pen, 0, 0, w, h);
    path(coords);
    cairo_set_fill_rule(pen, CAIRO_FILL_RULE_EVEN_ODD);
    cairo_set_operator(pen, CAIRO_OPERATOR_CLEAR);
    cairo_fill(pen);
    cairo_restore(pen);
  }
  void patch(const string &coords, int c) {
    path(coords);
    cairo_set_source_rgb(pen, (c >> 16) / 255., (c >> 8 & 255) / 255.,
                         (c & 255) / 255.);
    cairo_fill(pen);
  }
  void key(int x, int y, int low = 145, int tolerance = 31) {
    cairo_surface_flush(image);
    vector<int> stack = {y * w + x};
    while (!stack.empty()) {
      int i = stack.back();
      stack.pop_back();
      auto c = pixels[i];
      int r = c >> 16 & 255, g = c >> 8 & 255, b = c & 255;
      if (min({r, g, b}) < low || max({r, g, b}) - min({r, g, b}) > tolerance)
        continue;
      pixels[i] = 0;
      for (int j : {i - 1, i + 1, i - w, i + w})
        if (j >= 0 && j < w * h && pixels[j])
          stack.push_back(j);
    }
    cairo_surface_mark_dirty(image);
  }
  void holes(string coords, int low = 145, int tolerance = 31) {
    istringstream input(coords);
    int x, y;
    while (input >> x >> y)
      key(x, y, low, tolerance);
  }
  void save(string name) {
    cairo_surface_flush(image);
    vector<char> seen(w * h);
    for (int i = 0; i < w * h; i++) {
      if (!pixels[i] || seen[i])
        continue;
      vector<int> component = {i};
      seen[i] = 1;
      for (size_t k = 0; k < component.size(); k++) {
        int p = component[k];
        for (int j : {p - 1, p + 1, p - w, p + w})
          if (j >= 0 && j < w * h && pixels[j] && !seen[j]) {
            component.push_back(j);
            seen[j] = 1;
          }
      }
      if (component.size() < 1100)
        for (int p : component)
          pixels[p] = 0;
    }
    cairo_surface_mark_dirty(image);
    string dest = "out/cast/" + name + ".png";
    if (cairo_surface_write_to_png(image, (dest + ".tmp").c_str()) ||
        rename((dest + ".tmp").c_str(), dest.c_str()))
      throw runtime_error(dest);
    cairo_destroy(pen);
    cairo_surface_destroy(image);
  }
};
int main(int argc, char **argv) {
  if (argc != 2)
    return 1;
  string name = argv[1];
  Matte m(name);
  if (name == "box") {
    m.erase("0 0 1254 0 1254 1170 1104 1209 1065 1214 897 1230 740 1248 385 "
            "1218 250 1229 0 1200",
            true);
    m.holes("20 20 220 612 132 737 176 944 904 637 306 374 1240 1111", 150, 19);
  } else if (name == "rice") {
    m.erase(
        "100 450 149 401 151 385 162 372 211 293 264 240 312 211 350 196 406 "
        "185 458 189 510 201 554 226 600 277 617 304 646 346 668 371 697 374 "
        "701 428 723 455 757 490 787 512 786 530 725 540 800 711 805 741 851 "
        "715 851 846 719 836 610 817 507 817 403 821 382 831 317 832 253 818 "
        "194 827 159 874 91 864 110 674 184 565 55 567 51 481",
        true);

    m.holes("95 511 186 616 167 622 149 648 124 698 147 744 740 628 771 722 "
            "794 694 738 582 669 309 802 730 119 798 150 810 351 195 200 331 "
            "707 552 743 677 601 245 763 565 101 542 813 817",
            141, 46);
  } else if (name == "claude") {
    m.erase("10 75 590 75 611 157 623 185 625 200 638 204 639 216 648 222 648 "
            "234 661 245 664 254 703 278 721 292 738 536 740 607 774 638 814 "
            "672 940 690 939 985 750 994 734 1135 680 1250 0 1250",
            true);
    m.erase("752 635 769 647 785 670 795 703 802 708 801 684 780 657");
    m.erase("747 958 774 950 794 949 798 959 818 963 814 990 745 1000");
    m.erase("846 673 951 665 949 758 863 720");
    m.holes("718 347 872 677 42 100 172 340 160 458 44 1205 442 1182 740 584 "
            "736 635 820 683 818 767 856 815 894 805 774 903 768 948 810 940 "
            "708 918 790 977 876 931 391 1106 99 902 74 828 96 713 51 753 218 "
            "848 77 811 50 848 751 811");
    m.patch("382 656 472 660 469 703 380 698", 0x363342);
  } else if (name == "gemini") {
    m.erase(
        "0 69 553 70 563 199 606 207 621 248 639 270 626 302 607 343 637 410 "
        "640 481 671 491 679 457 696 462 696 511 671 512 660 546 676 524 689 "
        "518 690 566 703 564 707 579 678 594 687 610 678 633 678 649 666 659 "
        "648 701 648 758 669 769 651 785 646 809 630 790 626 784 619 815 611 "
        "940 582 1078 0 1078 0 467 82 463 60 420 117 402 107 320 0 296",
        true);
    m.erase("669 510 691 503 697 484 701 461 712 523 670 520 659 546 636 542 "
            "638 503");
    m.erase("615 285 618 282 647 300 644 304");
    m.erase("636 410 650 419 658 486 635 473 642 445");
    m.erase("674 484 679 446 713 464 699 497 692 484 692 470 685 463 685 479");
    m.erase("634 493 659 504 651 546 610 531 619 509 628 529 630 520");
    m.holes("684 471 652 515 645 485 663 712 261 187 5 75 24 465 313 182 145 "
            "313 144 365 180 418 610 433 604 274 607 306 637 513 598 519 663 "
            "535 656 468 48 598 94 608 44 672 47 739 84 689 56 811 96 798 183 "
            "741 216 733 238 835 343 962 570 819 563 706 611 829 633 748 70 "
            "1020 790 987 519 834");
    m.patch("388 585 464 596 459 630 380 620", 0x353852);
  } else if (name == "chatgpt") {
    m.erase("0 0 398 0 410 60 529 58 555 129 564 206 601 280 606 356 658 370 "
            "656 496 698 552 724 596 717 620 700 632 701 676 696 688 721 706 "
            "767 774 747 784 710 749 685 758 673 766 655 751 654 828 650 884 "
            "587 931 588 970 610 974 606 1068 0 1068",
            true);
    m.holes(
        "15 15 347 95 626 431 604 442 648 560 678 581 682 669 634 796 635 824 "
        "121 812 94 644 60 577 104 555 42 669 117 413 406 997 307 998 569 1016 "
        "619 461 642 442 606 889 732 768 719 778 581 950 581 976 615 781",
        195, 8);
    m.holes("22 445 104 1002 608 417 639 498 55 586 155 415 630 794 638 851 "
            "699 609 721 760 661 752",
            197, 8);
    m.holes("274 995 309 1001 446 1005 554 998 493 1036 341 1045");
    m.erase("655 399 660 380 744 514 730 540 704 551 686 542 658 520 655 516");
    m.erase("658 539 678 551 696 565 696 620 669 559");
    m.erase("671 631 688 660 692 684 674 673 676 652");
    m.erase("634 760 653 754 655 789");
    m.erase("592 918 600 914 646 884 650 975 590 974");
    m.erase("698 684 720 702 730 724 760 766 782 758 724 674");
    m.erase("659 342 672 349 663 438 655 488 660 503 751 576 771 385");
    m.erase("587 986 607 982 623 986 629 1066 590 1067");
    m.erase("651 497 672 520 704 547 730 585 720 552 675 500");
    m.erase("710 746 732 767 747 775 759 776 761 764 748 728 783 731 783 790 "
            "741 793 699 755");
    m.patch("371 577 456 583 452 625 367 619", 0x343145);
  } else if (name == "grok") {
    m.erase("0 62 557 61 608 234 601 275 552 267 544 281 546 368 557 386 556 "
            "411 544 442 551 464 572 492 578 518 575 537 622 519 630 541 610 "
            "548 653 557 666 578 651 595 579 590 581 606 564 670 565 689 560 "
            "704 573 727 574 754 561 772 517 783 527 814 484 836 490 869 475 "
            "881 421 895 420 910 365 928 441 1076 0 1076",
            true);
    m.erase("531 0 699 130 650 242 558 189");
    m.erase("568 544 581 537 598 534 619 527 623 533 622 540 611 547 629 556 "
            "650 561 659 570 658 582 650 589 610 594 584 589 575 586 581 600 "
            "580 616 680 620 680 483 579 480 575 535");
    m.holes("571 180 597 532 639 561 648 587 30 80 197 499 63 504 39 581 61 "
            "552 455 468 558 512 584 531 518 752 560 750 469 917 298 987 117 "
            "838 156 678 168 495 204 524 274 131 307 145 83 985 356 977");
    m.holes("563 271");
    m.patch("295 557 356 567 348 599 285 587", 0x2e2833);
  } else
    return 2;
  m.save(name);
}
