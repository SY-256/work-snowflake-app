class BankDocumentProcessor:
    def __init__(self, session, chunk_size=2000, overlap_size=200):
        self.session = session
        self.chunk_size = chunk_size
        self.overlap_size = overlap_size
        self.section_patterns = [
            (r"^#{1,6}[\s　]+[^\n]+", "markdown_heading"),
            (r"^第[０-９一二三四五六七八九十\d]+章[\s　]*[^\n]+", "chapter"),
            (
                r"^[０-９\d]{1,2}[\.\．][\s　]*[ぁ-んァ-ヶー一-龠]+[^\n]*",
                "numbered_section",
            ),
            (
                r"^[０-９\d]{1,2}[\s　]+[ぁ-んァ-ヶー一-龠]+[^\n]*",
                "numbered_space_section",
            ),
            (r"^[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩⅪⅫⅰⅱⅲⅳⅴⅵⅶⅷⅸⅹ]+[\.\．]?[\s　]*[^\n]+", "roman_section"),
            (
                r"^[（\(][０-９\d]{1,2}[）\)][\s　]*[ぁ-んァ-ヶー一-龠]+[^\n]*",
                "parenthesis_section",
            ),
            (r"^[■□▲△●○◆◇][\s　]*[^\n]+", "symbol_heading"),
            (r"^【[^】]+】", "bracket_heading"),
            (r"^[一二三四五六七八九十]{1,3}[\.\．、][\s　]*[^\n]+", "kanji_numbered"),
        ]

    def clean_whitespace(self, text: str) -> str:
        """無駄な空白を除去する総合的な処理"""
        if not text:
            return ""

        # 1. 改行の正規化（複数の改行を2つまでに制限）
        text = re.sub(r"\n{3,}", "\n\n", text)

        # 2. 行末の空白を除去（全角・半角スペース、タブ）
        text = re.sub(r"[\s　\t]+\n", "\n", text)

        # 3. 行頭の不要な空白を除去（ただし、インデントは保持）
        lines = text.split("\n")
        cleaned_lines = []

        for line in lines:
            # 完全に空白のみの行は空行に
            if re.match(r"^[\s　\t]+$", line):
                cleaned_lines.append("")
            else:
                # 行頭の連続する空白を適切に処理
                # インデント（2つ以上の全角スペース）は保持
                if line.startswith("　　"):
                    # インデントは保持
                    cleaned_lines.append(line.rstrip())
                else:
                    # それ以外の行頭空白は除去
                    cleaned_lines.append(line.strip())

        text = "\n".join(cleaned_lines)

        # 4. 連続する全角・半角スペースを1つに統一
        text = re.sub(r"[\s　]{2,}", " ", text)

        # 5. 特殊な空白文字を通常の空白に置換
        # ゼロ幅スペース、ノンブレーキングスペースなど
        text = re.sub(r"[\u200b\u00a0\u3000]+", " ", text)

        # 6. タブを全角スペース2つに変換
        text = text.replace("\t", "　　")

        # 7. 文末と文頭の空白を除去
        text = text.strip()

        return text

    def clean_section_content(self, content: str) -> str:
        """セクション内容の空白処理"""
        # 基本的な空白処理
        content = self.clean_whitespace(content)

        # セクション固有の処理
        # 箇条書きの整形（・や-の前の空白を統一）
        content = re.sub(r"\n[\s　]*([・•◦▪▫－―—-])", r"\n\1", content)

        # 番号付きリストの整形
        content = re.sub(r"\n[\s　]*([０-９\d]+[\.\)）])", r"\n\1", content)

        return content

    def preprocess_document(self, content: str) -> str:
        """文書全体の前処理"""
        # 1. 基本的な空白処理
        content = self.clean_whitespace(content)

        # 2. 特殊文字の正規化
        # 全角英数字を半角に（オプション）
        # content = self.normalize_characters(content)

        # 3. 改ページ記号などの除去
        content = re.sub(r"[\f\v]", "\n", content)  # フォームフィード、垂直タブ

        # 4. ページ番号の除去（オプション）
        # 例: 単独行の数字（1, 2, 3...）を除去
        content = re.sub(r"^\s*\d+\s*$", "", content, flags=re.MULTILINE)

        # 5. ヘッダー・フッターの除去パターン（必要に応じて）
        # 例: 繰り返し出現する行を検出して除去

        return content

    def split_document_with_overlap(self, content, bank_name, doc_type, year):
        """空白処理を含む文書分割"""
        # 前処理
        content = self.preprocess_document(content)

        chunks = []
        sections = self.detect_and_split_sections(content)
        global_page_num = 1

        for section_idx, section in enumerate(sections):
            section_title = section["title"]
            # セクション内容も空白処理
            section_content = self.clean_section_content(section["content"])

            # 空白除去後に内容がない場合はスキップ
            if not section_content or len(section_content.strip()) == 0:
                continue

            if len(section_content) <= self.chunk_size:
                chunks.append(
                    {
                        "doc_id": f"{bank_name}_{doc_type}_{year}_{global_page_num:04d}",
                        "bank_name": bank_name,
                        "document_type": doc_type,
                        "fiscal_year": year,
                        "page_number": global_page_num,
                        "section_title": section_title,
                        "content": section_content,
                        "char_count": len(section_content),
                        "has_overlap": False,
                        "is_section_start": True,
                        "is_section_end": True,
                        "section_index": section_idx,
                    }
                )
                global_page_num += 1
            else:
                # 大きなセクションの分割処理（既存のロジック）
                section_chunks = self.split_section_with_overlap(
                    section_content, section_title, section_idx
                )

                for i, chunk_data in enumerate(section_chunks):
                    chunks.append(
                        {
                            "doc_id": f"{bank_name}_{doc_type}_{year}_{global_page_num:04d}",
                            "bank_name": bank_name,
                            "document_type": doc_type,
                            "fiscal_year": year,
                            "page_number": global_page_num,
                            "section_title": section_title,
                            "content": chunk_data["content"],
                            "char_count": len(chunk_data["content"]),
                            "has_overlap": chunk_data["has_overlap"],
                            "is_section_start": i == 0,
                            "is_section_end": i == len(section_chunks) - 1,
                            "section_index": section_idx,
                            "chunk_in_section": i + 1,
                            "total_chunks_in_section": len(section_chunks),
                        }
                    )
                    global_page_num += 1

        return chunks

    def process_multi_record_document(self, records_df, bank_name, doc_type, year):
        """複数レコードの処理（空白処理付き）"""
        sorted_records = records_df.sort("page_number").collect()

        all_chunks = []
        current_section = "はじめに"
        last_content_tail = ""

        for idx, record in enumerate(sorted_records):
            page_num = record["page_number"]
            # 各ページの内容も空白処理
            content = self.clean_whitespace(record["content"])

            # 空のページはスキップ
            if not content or len(content.strip()) == 0:
                continue

            # 以降は既存のロジック...
            # オーバーラップ処理など
