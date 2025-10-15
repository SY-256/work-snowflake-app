class BankDocumentProcessor:
    def __init__(self, session, chunk_size=2000, overlap_size=200):
        self.session = session
        self.chunk_size = chunk_size
        self.overlap_size = overlap_size

        # 全角スペース対応のセクション検出パターン
        self.section_patterns = [
            # Markdown見出し（行頭の#）
            (r"^#{1,6}[\s　]+[^\n]+", "markdown_heading"),
            # 第X章（全角スペース対応）
            (r"^第[０-９一二三四五六七八九十\d]+章[\s　]*[^\n]+", "chapter"),
            # 数字付き見出し（全角スペース対応、後に日本語が続く場合のみ）
            (
                r"^[０-９\d]{1,2}[\.\．][\s　]*[ぁ-んァ-ヶー一-龠]+[^\n]*",
                "numbered_section",
            ),
            # 数字と全角スペースのパターン
            (
                r"^[０-９\d]{1,2}[\s　]+[ぁ-んァ-ヶー一-龠]+[^\n]*",
                "numbered_space_section",
            ),
            # ローマ数字見出し（全角スペース対応）
            (r"^[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩⅪⅫⅰⅱⅲⅳⅴⅵⅶⅷⅸⅹ]+[\.\．]?[\s　]*[^\n]+", "roman_section"),
            # 括弧付き数字の見出し（全角スペース対応）
            (
                r"^[（\(][０-９\d]{1,2}[）\)][\s　]*[ぁ-んァ-ヶー一-龠]+[^\n]*",
                "parenthesis_section",
            ),
            # 記号付き見出し（全角スペース対応）
            (r"^[■□▲△●○◆◇][\s　]*[^\n]+", "symbol_heading"),
            # 【】で囲まれた見出し
            (r"^【[^】]+】", "bracket_heading"),
            # 全角数字付き見出し（全角スペース対応）
            (r"^[一二三四五六七八九十]{1,3}[\.\．、][\s　]*[^\n]+", "kanji_numbered"),
            # アルファベット付き見出し（A. B. など）
            (r"^[A-Zａ-ｚ][\.\．][\s　]*[^\n]+", "alpha_section"),
            # 丸数字見出し
            (r"^[①-⑳][\s　]*[^\n]+", "circled_number"),
        ]

    def normalize_spaces(self, text: str) -> str:
        """全角・半角スペースの正規化"""
        # 連続する全角・半角スペースを単一スペースに
        text = re.sub(r"[\s　]+", " ", text)
        return text.strip()

    def is_valid_section_header(self, text: str, pattern_type: str) -> bool:
        """見出しとして妥当かチェック（改良版）"""

        # スペースを正規化
        normalized_text = self.normalize_spaces(text)

        # 短すぎる場合は除外
        if len(normalized_text) < 3:
            return False

        # 数値のみの行は除外（全角スペースを考慮）
        if re.match(r"^[\d０-９\.\,\s　％%円兆億万千百十]+$", text.strip()):
            return False

        # 金額表現は除外
        if re.search(r"[\d０-９]+(千|百|十|億|兆|万)?円", text):
            return False

        # パーセンテージのみの行は除外
        if re.match(r"^[\d０-９\.\,\s　]+[％%]$", text.strip()):
            return False

        # 日付のみの行は除外
        if re.match(
            r"^[\d０-９]{4}年[\d０-９]{1,2}月[\d０-９]{1,2}日$", normalized_text
        ):
            return False

        # 数字付き見出しの場合、追加チェック
        if pattern_type in [
            "numbered_section",
            "numbered_space_section",
            "parenthesis_section",
        ]:
            # 数字と記号を除いた日本語部分を抽出
            japanese_part = re.sub(r"^[\d０-９\(\)（）\.\．\s　]+", "", text)
            if len(japanese_part) < 4:  # 日本語部分が短すぎる
                return False

            # 数値の列挙（1 2 3...）でないかチェック
            if re.match(r"^[\d０-９\s　]+$", normalized_text):
                return False

        # タブ文字だけの行は除外
        if text.strip() == "\t":
            return False

        return True

    def split_document_with_overlap(self, content, bank_name, doc_type, year):
        """全角スペース対応の文書分割"""

        # 前処理：タブを全角スペースに変換（オプション）
        content = content.replace("\t", "　　")

        chunks = []
        current_section = "はじめに"

        # セクション検出
        all_matches = []
        for pattern, pattern_type in self.section_patterns:
            for match in re.finditer(pattern, content, re.MULTILINE):
                matched_text = match.group()

                # 見出しとして妥当かチェック
                if self.is_valid_section_header(matched_text, pattern_type):
                    # 見出しテキストを正規化
                    normalized_title = self.normalize_spaces(matched_text)

                    all_matches.append(
                        {
                            "pos": match.start(),
                            "title": normalized_title,
                            "original_title": matched_text.strip(),
                            "type": pattern_type,
                        }
                    )

        # 位置順にソート
        all_matches.sort(key=lambda x: x["pos"])

        # 近接する見出しをマージ
        filtered_matches = []
        for i, match in enumerate(all_matches):
            if i == 0:
                filtered_matches.append(match)
            else:
                prev_match = filtered_matches[-1]
                distance = match["pos"] - prev_match["pos"]

                # 50文字以内に次の見出しがある場合は、より重要な方を選択
                if distance < 50:
                    priority = {
                        "chapter": 1,
                        "numbered_section": 2,
                        "numbered_space_section": 2,
                        "roman_section": 2,
                        "markdown_heading": 3,
                        "symbol_heading": 4,
                        "bracket_heading": 5,
                        "parenthesis_section": 6,
                        "alpha_section": 7,
                        "kanji_numbered": 8,
                        "circled_number": 9,
                    }

                    if priority.get(match["type"], 10) < priority.get(
                        prev_match["type"], 10
                    ):
                        filtered_matches[-1] = match
                else:
                    filtered_matches.append(match)

        # セクションを構築（以下同じ）
        sections = []
        last_pos = 0

        for match in filtered_matches:
            if match["pos"] > last_pos:
                section_content = content[last_pos : match["pos"]]
                sections.append(
                    {
                        "title": current_section,
                        "content": section_content,
                        "start": last_pos,
                    }
                )
            current_section = match["title"]
            last_pos = match["pos"]

        # 最後のセクション
        if last_pos < len(content):
            sections.append(
                {
                    "title": current_section,
                    "content": content[last_pos:],
                    "start": last_pos,
                }
            )

        # チャンク分割（オーバーラップあり）
        page_num = 1
        for section in sections:
            section_content = section["content"].strip()
            if not section_content:
                continue

            if len(section_content) > self.chunk_size:
                stride = self.chunk_size - self.overlap_size

                for i in range(0, len(section_content), stride):
                    start_pos = i
                    end_pos = min(i + self.chunk_size, len(section_content))

                    if i > 0:
                        actual_start = max(0, start_pos - self.overlap_size)
                        chunk_content = section_content[actual_start:end_pos]
                    else:
                        chunk_content = section_content[start_pos:end_pos]

                    chunks.append(
                        {
                            "doc_id": f"{bank_name}_{doc_type}_{year}_{page_num:04d}",
                            "bank_name": bank_name,
                            "document_type": doc_type,
                            "fiscal_year": year,
                            "page_number": page_num,
                            "section_title": section["title"],
                            "content": chunk_content,
                            "char_count": len(chunk_content),
                            "has_overlap": i > 0,
                            "chunk_start": start_pos,
                            "chunk_end": end_pos,
                        }
                    )
                    page_num += 1

                    if end_pos >= len(section_content):
                        break
            else:
                chunks.append(
                    {
                        "doc_id": f"{bank_name}_{doc_type}_{year}_{page_num:04d}",
                        "bank_name": bank_name,
                        "document_type": doc_type,
                        "fiscal_year": year,
                        "page_number": page_num,
                        "section_title": section["title"],
                        "content": section_content,
                        "char_count": len(section_content),
                        "has_overlap": False,
                        "chunk_start": 0,
                        "chunk_end": len(section_content),
                    }
                )
                page_num += 1

        return chunks
