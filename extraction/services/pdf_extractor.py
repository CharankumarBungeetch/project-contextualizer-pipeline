"""
PDF extraction service using multiple libraries for robust extraction.
"""
import re
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import pdfplumber
try:
    from pypdf import PdfReader
except ImportError:
    # Fallback for older installations
    import PyPDF2
    PdfReader = PyPDF2.PdfReader
import fitz  # PyMuPDF
from PIL import Image
from loguru import logger


class PDFExtractor:
    """Base class for PDF extraction."""
    
    def __init__(self, pdf_path: str):
        self.pdf_path = Path(pdf_path)
        if not self.pdf_path.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    
    def extract_text(self) -> str:
        """Extract all text from PDF."""
        text = ""
        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            logger.error(f"Error extracting text with pdfplumber: {e}")
            # Fallback to pypdf
            try:
                with open(self.pdf_path, 'rb') as file:
                    pdf_reader = PdfReader(file)
                    for page in pdf_reader.pages:
                        text += page.extract_text() + "\n"
            except Exception as e2:
                logger.error(f"Error extracting text with pypdf: {e2}")
                raise
        return text
    
    def extract_images(self, output_dir: Path) -> List[Dict[str, Any]]:
        """Extract images from PDF with labels/tags."""
        images = []
        try:
            doc = fitz.open(self.pdf_path)
            for page_num in range(len(doc)):
                page = doc[page_num]
                image_list = page.get_images()
                
                for img_index, img in enumerate(image_list):
                    try:
                        xref = img[0]
                        base_image = doc.extract_image(xref)
                        image_bytes = base_image["image"]
                        image_ext = base_image["ext"]
                        
                        # Save image
                        image_filename = f"{self.pdf_path.stem}_page{page_num + 1}_img{img_index + 1}.{image_ext}"
                        image_path = output_dir / image_filename
                        image_path.parent.mkdir(parents=True, exist_ok=True)
                        
                        with open(image_path, "wb") as img_file:
                            img_file.write(image_bytes)
                        
                        # Extract labels from surrounding text
                        labels = self._extract_image_labels(page, img)
                        
                        images.append({
                            'path': str(image_path),
                            'page_number': page_num + 1,
                            'labels': labels,
                            'filename': image_filename
                        })
                    except Exception as e:
                        logger.warning(f"Error extracting image {img_index} from page {page_num + 1}: {e}")
            
            doc.close()
        except Exception as e:
            logger.error(f"Error extracting images: {e}")
        
        return images
    
    def _extract_image_labels(self, page, image_info) -> List[str]:
        """Extract labels/tags from text near the image."""
        labels = []
        try:
            # Get text blocks near the image
            text_blocks = page.get_text("blocks")
            image_rect = page.get_image_bbox(image_info[7]) if len(image_info) > 7 else None
            
            if image_rect:
                for block in text_blocks:
                    if block[1] < image_rect.y1 + 50 and block[3] > image_rect.y0 - 50:
                        text = block[4].strip()
                        if text and len(text) < 200:  # Likely a label
                            labels.append(text)
        except Exception as e:
            logger.warning(f"Error extracting image labels: {e}")
        
        return labels[:5]  # Limit to 5 labels
    
    def _is_numeric_value(self, value: str) -> bool:
        """Check if a string is primarily numeric."""
        # Remove common formatting
        cleaned = value.replace(',', '').replace('.', '').replace('-', '').strip()
        return cleaned.isdigit() or cleaned == ''
    
    def _is_section_header(self, item_name: str) -> bool:
        """Check if an item name looks like a section header or category rather than an actual cost item."""
        if not item_name:
            return True
        
        item_lower = item_name.lower().strip()
        
        # Common patterns that indicate section headers
        header_patterns = [
            r'^[①-⑨]',  # Chinese numbering
            r'^[0-9]+\.[0-9]+',  # Numbered subsections like "1.1", "2.3.4"
            r'^[0-9]+\.\s*$',  # Numbered sections like "1.", "2." (just number and dot)
            r'^[a-z]\)',  # Lettered subsections like "a)", "b)"
            r'^\([0-9]+\)',  # Numbered items in parentheses like "(1)", "(2)"
            r'^（[0-9]+）',  # Chinese parentheses numbering
            r'^section\s+[a-z]',  # "Section A", "Section C"
            r'^industrial\s+sector',  # "1 industrial sector"
            r'^total$',  # Just "Total"
            r'^quantity$',  # Just "Quantity"
            r'^area\s*\(',  # "Area (m2)"
            r'^number\s*\(',  # "number (sheets)"
            r'^weight\s*\(',  # "weight (t)"
            r'^length\s*\(',  # "length (m)"
            r'^steel\s+sheet\s+pile$',  # Just "Steel sheet pile"
            r'^decking\s+sheet$',  # Just "Decking sheet"
            r'^maingirder\s+weight$',  # Just "Maingirder weight"
            r'^bearing\s+pile\s+weight$',  # Just "Bearing pile weight"
            r'^improvement\s+work\s+cost',  # Section headers
            r'^construction\s+cost',  # Section headers
            r'^installation\s+work\s+cost',  # Section headers
            r'^civil\s+works',  # "CIVIL WORKS"
            r'^bridge\s+works',  # "BRIDGE WORKS"
            r'^drain\s+worker',  # "DRAIN WORKER"
            r'^railroad\s+crossing',  # "RAILLOAD CROSSING"
            r'^girder\s+viaduct\s+works',  # "GIRDER VIADUCT WORKS"
            r'^[0-9]+\s+industrial\s+sector',  # "1 industrial sector", "2 industrial sectors"
        ]
        
        for pattern in header_patterns:
            if re.search(pattern, item_lower):
                return True
        
        # Check if it's very short and looks like a label
        if len(item_name) < 10 and any(char in item_name for char in ['(', ')', '（', '）']):
            return True
        
        # Check if it contains only common header words
        header_words = {'area', 'number', 'weight', 'length', 'quantity', 'total', 'section', 'item'}
        words = set(item_lower.split())
        if len(words) <= 2 and words.issubset(header_words):
            return True
        
        return False


class URACircularExtractor(PDFExtractor):
    """Extractor for URA Circular on GFA Area Definition."""
    
    def extract_regulatory_rules(self) -> List[Dict[str, Any]]:
        """Extract regulatory rules from URA Circular."""
        text = self.extract_text()
        rules = []
        
        # Pattern to find Q&A sections (Q1, Q2, etc.)
        qa_pattern = r'(Q\d+)[:\s]+(.*?)(?=Q\d+|$)'
        matches = re.finditer(qa_pattern, text, re.DOTALL | re.IGNORECASE)
        
        for match in matches:
            rule_id = match.group(1).strip()
            content = match.group(2).strip()
            
            # Extract summary (first sentence or first 200 chars)
            summary = content.split('.')[0] if '.' in content else content[:200]
            if len(summary) > 200:
                summary = summary[:197] + "..."
            
            # Extract measurement basis (look for keywords)
            measurement_basis = self._extract_measurement_basis(content)
            
            rules.append({
                'rule_id': rule_id,
                'rule_summary': summary,
                'measurement_basis': measurement_basis,
                'full_content': content
            })
        
        logger.info(f"Extracted {len(rules)} regulatory rules from URA Circular")
        return rules
    
    def _extract_measurement_basis(self, content: str) -> str:
        """Extract measurement basis from rule content."""
        # Look for measurement-related keywords
        measurement_keywords = [
            'middle of the external wall',
            'edge of the covered area',
            'measurement',
            'offset',
            'distance',
            'area',
            'GFA',
            'gross floor area'
        ]
        
        sentences = content.split('.')
        measurement_sentences = []
        
        for sentence in sentences:
            sentence_lower = sentence.lower()
            if any(keyword in sentence_lower for keyword in measurement_keywords):
                measurement_sentences.append(sentence.strip())
        
        if measurement_sentences:
            return '. '.join(measurement_sentences[:2])  # First 2 relevant sentences
        else:
            return content[:200] if len(content) > 200 else content


class ProjectScheduleExtractor(PDFExtractor):
    """Extractor for Project Schedule Document."""
    
    def extract_tasks(self) -> List[Dict[str, Any]]:
        """Extract project tasks from schedule document."""
        tasks = []
        seen_task_ids = set()  # Track to avoid duplicates
        
        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                for page in pdf.pages:
                    # Try to extract tables
                    tables = page.extract_tables()
                    
                    for table in tables:
                        if not table:
                            continue
                        
                        # Look for header row - be more flexible
                        header_row = None
                        for i, row in enumerate(table):
                            if row:
                                row_text = ' '.join(str(cell) for cell in row if cell).lower()
                                # Look for common schedule table headers
                                if any(keyword in row_text for keyword in ['task', 'id', 'duration', 'start', 'finish', 'name']):
                                    header_row = i
                                    break
                        
                        # If no header found, try first row if it looks like data
                        if header_row is None and len(table) > 0:
                            first_row = table[0]
                            # Check if first row has a numeric ID
                            if first_row and any(str(cell).strip().isdigit() for cell in first_row if cell):
                                header_row = -1  # Start from first row
                        
                        # Extract data rows
                        start_idx = header_row + 1 if header_row is not None else 0
                        for row in table[start_idx:]:
                            if not row or len(row) < 2:
                                continue
                            
                            task_data = self._parse_task_row(row)
                            if task_data and task_data['task_id'] not in seen_task_ids:
                                seen_task_ids.add(task_data['task_id'])
                                tasks.append(task_data)
        except Exception as e:
            logger.error(f"Error extracting tasks: {e}")
        
        # Also try text-based extraction
        text = self.extract_text()
        text_tasks = self._extract_tasks_from_text(text, seen_task_ids)
        tasks.extend(text_tasks)
        
        logger.info(f"Extracted {len(tasks)} tasks from Project Schedule")
        return tasks
    
    def _parse_task_row(self, row: List) -> Optional[Dict[str, Any]]:
        """Parse a single task row."""
        try:
            # Clean row data
            row = [str(cell).strip() if cell else '' for cell in row]
            
            # Skip empty rows
            if not any(cell for cell in row):
                return None
            
            # Try to find task_id (usually first numeric column, but could be anywhere)
            task_id = None
            for cell in row:
                if cell:
                    # Try to extract number from cell (could be "1", "166", etc.)
                    num_match = re.search(r'^(\d+)$', cell.strip())
                    if num_match:
                        potential_id = int(num_match.group(1))
                        # Valid task IDs are usually > 0 and < 10000 (reasonable range)
                        if 0 < potential_id < 10000:
                            task_id = potential_id
                            break
            
            if not task_id:
                return None
            
            # Find task name - combine text cells, skip numeric ones
            task_name_parts = []
            found_id = False
            for cell in row:
                if cell:
                    # Check if this is the task_id cell
                    if cell.strip() == str(task_id):
                        found_id = True
                        continue
                    # Skip if it's just a number or date
                    if re.match(r'^(\d+|\d+[/-]\d+[/-]\d+|days?)$', cell.strip(), re.IGNORECASE):
                        continue
                    # Skip if it's very short and looks like a label
                    if len(cell.strip()) < 3:
                        continue
                    # Add to task name
                    if found_id:  # Only add cells after finding the ID
                        task_name_parts.append(cell.strip())
            
            task_name = ' '.join(task_name_parts).strip()
            
            # If no task name found, try to get it from any text cell
            if not task_name:
                for cell in row:
                    if cell and len(cell) > 5 and not self._is_numeric_value(cell):
                        # Skip if it looks like a date or duration
                        if not re.match(r'^\d+[/-]\d+[/-]\d+|\d+\s*days?$', cell, re.IGNORECASE):
                            task_name = cell
                            break
            
            if not task_name or len(task_name) < 3:
                return None
            
            # Try to extract dates and duration
            dates = []
            for cell in row:
                # Look for date patterns
                date_match = re.search(r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})', str(cell))
                if date_match:
                    try:
                        date_str = date_match.group(1)
                        # Try different date formats
                        for fmt in ['%m/%d/%Y', '%d/%m/%Y', '%Y-%m-%d', '%m-%d-%Y']:
                            try:
                                date = datetime.strptime(date_str, fmt).date()
                                dates.append(date)
                                break
                            except:
                                continue
                    except:
                        pass
            
            start_date = dates[0] if dates else None
            finish_date = dates[1] if len(dates) > 1 else dates[0] if dates else None
            
            # Calculate duration if we have dates
            duration_days = None
            if start_date and finish_date:
                duration_days = (finish_date - start_date).days
            
            # Look for duration in row
            if not duration_days:
                for cell in row:
                    duration_match = re.search(r'(\d+)\s*(days?|d)', str(cell), re.IGNORECASE)
                    if duration_match:
                        duration_days = int(duration_match.group(1))
                        break
            
            if not task_name or not task_id:
                return None
            
            return {
                'task_id': task_id,
                'task_name': task_name,
                'duration_days': duration_days or 0,
                'start_date': start_date,
                'finish_date': finish_date
            }
        except Exception as e:
            logger.warning(f"Error parsing task row: {e}")
            return None
    
    def _extract_tasks_from_text(self, text: str, seen_task_ids: set) -> List[Dict[str, Any]]:
        """Extract tasks from unstructured text using regex patterns."""
        tasks = []
        
        # Pattern to find tasks like: "1 Procurement 279 days Wed 1/11/06 Mon 2/5/07"
        # or "2 Schematic Design Review 40 days Wed 1/11/06 Tue 3/7/06"
        pattern = r'^(\d+)\s+([A-Z][^\d]+?)\s+(\d+)\s+days?\s+([A-Za-z]{3}\s+\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\s+([A-Za-z]{3}\s+\d{1,2}[/-]\d{1,2}[/-]\d{2,4})'
        
        lines = text.split('\n')
        for line in lines:
            match = re.search(pattern, line, re.MULTILINE)
            if match:
                task_id = int(match.group(1))
                if task_id in seen_task_ids:
                    continue
                
                task_name = match.group(2).strip()
                duration_days = int(match.group(3))
                start_str = match.group(4).strip()
                finish_str = match.group(5).strip()
                
                # Parse dates
                start_date = None
                finish_date = None
                for date_str in [start_str, finish_str]:
                    for fmt in ['%a %m/%d/%y', '%a %m/%d/%Y', '%a %m-%d-%y', '%a %m-%d-%Y']:
                        try:
                            date = datetime.strptime(date_str, fmt).date()
                            if start_date is None:
                                start_date = date
                            else:
                                finish_date = date
                            break
                        except:
                            continue
                
                tasks.append({
                    'task_id': task_id,
                    'task_name': task_name,
                    'duration_days': duration_days,
                    'start_date': start_date,
                    'finish_date': finish_date
                })
                seen_task_ids.add(task_id)
        
        return tasks


class ConstructionCostingExtractor(PDFExtractor):
    """Extractor for Construction Planning and Costing document."""
    
    # Rupiah to Yen conversion rate (from document: 110 Rp = 1 yen)
    RUPIAH_TO_YEN = 110.0
    
    def extract_cost_items(self) -> List[Dict[str, Any]]:
        """Extract cost items from construction planning and costing document."""
        cost_items = []
        
        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                for page in pdf.pages:
                    # Try to extract tables
                    tables = page.extract_tables()
                    
                    for table in tables:
                        if not table:
                            continue
                        
                        # Look for header row with cost-related keywords
                        header_row = None
                        for i, row in enumerate(table):
                            if row and any(keyword in str(cell).lower() 
                                         for keyword in ['item', 'cost', 'price', 'quantity', 'total']
                                         for cell in row if cell):
                                header_row = i
                                break
                        
                        if header_row is None:
                            continue
                        
                        # Extract data rows
                        for row in table[header_row + 1:]:
                            if not row or len(row) < 3:
                                continue
                            
                            cost_item = self._parse_cost_row(row)
                            if cost_item:
                                cost_items.append(cost_item)
        except Exception as e:
            logger.error(f"Error extracting cost items: {e}")
        
        # Also try text-based extraction for unstructured data
        text = self.extract_text()
        text_items = self._extract_cost_items_from_text(text)
        cost_items.extend(text_items)
        
        # Filter out items with all zero values and section headers
        # Also filter out time units and very short item names
        time_units = {'month', 'months', 'day', 'days', 'hour', 'hours', 'year', 'years', 'week', 'weeks'}
        cost_items = [
            item for item in cost_items 
            if (item.get('quantity', 0) > 0 or item.get('unit_price_yen', 0) > 0 or item.get('total_cost_yen', 0) > 0)
            and not self._is_section_header(item.get('item_name', ''))
            and item.get('item_name', '').lower() not in time_units
            and len(item.get('item_name', '')) >= 5
            and (item.get('unit_price_yen', 0) > 1.0 or item.get('quantity', 0) > 0)  # Filter out tiny prices that are likely false positives
        ]
        
        logger.info(f"Extracted {len(cost_items)} cost items from Construction Planning and Costing")
        return cost_items
    
    def _parse_cost_row(self, row: List) -> Optional[Dict[str, Any]]:
        """Parse a single cost item row."""
        try:
            # Clean row data
            row = [str(cell).strip() if cell else '' for cell in row]
            
            # Find item name (usually first text column with substantial content)
            item_name = None
            for cell in row:
                if cell and len(cell) > 3 and not self._is_numeric_value(cell):
                    item_name = cell
                    break
            
            if not item_name:
                return None
            
            # Skip section headers and category names
            if self._is_section_header(item_name):
                return None
            
            # Check if item name starts with a section number pattern (e.g., "1.1.4.", "2.3.")
            if re.match(r'^[0-9]+(\.[0-9]+)+\.?\s+', item_name):
                return None
            
            # Extract quantity (look for numeric values with units like t, m3, etc.)
            quantity = None
            quantity_str = None
            for cell in row:
                # Pattern: number followed by unit (e.g., "736.2t", "120,000.0m3")
                # But exclude section numbers like "1.1.4" which have multiple dots
                qty_match = re.search(r'([\d,]+\.?\d*)\s+([a-zA-Z]{1,3})', str(cell))
                if qty_match:
                    quantity_str = qty_match.group(1).replace(',', '')
                    # Skip if it looks like a section number (has multiple dots or is very small)
                    if quantity_str.count('.') > 1:
                        continue
                    try:
                        qty_value = float(quantity_str)
                        # Valid quantities are usually > 0.1 (avoid treating "1.0" section numbers as quantities)
                        # But allow small quantities if they have a unit
                        unit = qty_match.group(2).lower()
                        if qty_value > 0.1 or unit in ['t', 'm3', 'm2', 'm', 'no', 'on', 'kg', 'ton']:
                            quantity = qty_value
                            break
                    except ValueError:
                        continue
            
            # Extract unit price (look for yen OR rupiah values)
            unit_price_yen = None
            for cell in row:
                # Pattern: number followed by "yen", "¥", "Rp", or "rp"
                price_match = re.search(r'([\d,]+\.?\d*)\s*(yen|¥|Y|Rp|rp|pR)', str(cell), re.IGNORECASE)
                if price_match:
                    price_str = price_match.group(1).replace(',', '')
                    currency = price_match.group(2).lower() if price_match.group(2) else ''
                    try:
                        price_value = float(price_str)
                        # Convert Rupiah to Yen
                        if 'rp' in currency or (len(currency) == 1 and currency == 'p'):
                            unit_price_yen = price_value / self.RUPIAH_TO_YEN
                        else:
                            unit_price_yen = price_value
                        break
                    except ValueError:
                        continue
            
            # Extract total cost (support Rp)
            total_cost_yen = None
            for cell in row:
                # Look for larger numbers that might be total cost
                total_match = re.search(r'([\d,]+\.?\d*)\s*(yen|¥|Y|Rp|rp|pR)', str(cell), re.IGNORECASE)
                if total_match:
                    total_str = total_match.group(1).replace(',', '')
                    currency = total_match.group(2).lower() if total_match.group(2) else ''
                    try:
                        total_value = float(total_str)
                        # Convert Rupiah to Yen
                        if 'rp' in currency or (len(currency) == 1 and currency == 'p'):
                            total_cost_yen = total_value / self.RUPIAH_TO_YEN
                        else:
                            total_cost_yen = total_value
                        # If we found a total but no unit price, this might be the unit price
                        if unit_price_yen is None and total_cost_yen < 1000000:
                            unit_price_yen = total_cost_yen
                            total_cost_yen = None
                        break
                    except ValueError:
                        continue
            
            # Calculate total if we have quantity and unit price
            if quantity and unit_price_yen and not total_cost_yen:
                total_cost_yen = quantity * unit_price_yen
            
            # Determine cost type (foreign or local)
            cost_type = "local cost"
            row_text = ' '.join(row).lower()
            if 'foreign' in row_text:
                cost_type = "Foreign cost"
            elif 'local' in row_text:
                cost_type = "local cost"
            
            if not item_name:
                return None
            
            # Skip items with all zero values (no meaningful data)
            if (quantity or 0) == 0 and (unit_price_yen or 0) == 0 and (total_cost_yen or 0) == 0:
                return None
            
            # Skip items that have quantity but no price/total - likely section headers
            # Real cost items should have either a unit price or total cost
            if (quantity or 0) > 0 and (unit_price_yen or 0) == 0 and (total_cost_yen or 0) == 0:
                # Check if item name looks like a section header
                if self._is_section_header(item_name):
                    return None
            
            return {
                'item_name': item_name,
                'quantity': quantity or 0,
                'unit_price_yen': unit_price_yen or 0,
                'total_cost_yen': total_cost_yen or 0,
                'cost_type': cost_type
            }
        except Exception as e:
            logger.warning(f"Error parsing cost row: {e}")
            return None
    
    def _extract_cost_items_from_text(self, text: str) -> List[Dict[str, Any]]:
        """Extract cost items from unstructured text using regex patterns."""
        cost_items = []
        
        # Time units to exclude
        time_units = {'month', 'months', 'day', 'days', 'hour', 'hours', 'year', 'years', 'week', 'weeks'}
        
        # Pattern to find cost items in text - support both Yen and Rupiah
        patterns = [
            r'([A-Z][^:]+?):\s*([\d,]+\.?\d*)\s*([a-zA-Z]+)\s*([\d,]+\.?\d*)\s*(yen|¥|Rp|rp)',
            r'([A-Z][^:]+?)\s+([\d,]+\.?\d*)\s*([a-zA-Z]+)\s+@\s*([\d,]+\.?\d*)\s*(yen|¥|Rp|rp)',
            # Unit price table format: "1.1 Land preparation m2 15,362" (assume Rp if no currency)
            r'(\d+\.\d+)\s+([A-Za-z][^0-9]+?)\s+([a-zA-Z]{1,3})\s+([\d,]+)',
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                try:
                    if len(match.groups()) == 4 and not any(x in match.group(0).lower() for x in ['yen', 'rp', '¥']):
                        # Unit price table format (no currency specified, assume Rp)
                        item_code = match.group(1)
                        item_name = match.group(2).strip()
                        unit = match.group(3).lower()
                        price_str = match.group(4).replace(',', '')
                        
                        # Skip time units
                        if unit in time_units:
                            continue
                        
                        # Skip if item name is too short or looks like a time unit
                        if len(item_name) < 5 or item_name.lower() in time_units:
                            continue
                        
                        price_rp = float(price_str)
                        unit_price_yen = price_rp / self.RUPIAH_TO_YEN
                        
                        # Only add if price is reasonable (not too small, likely a typo)
                        if unit_price_yen > 1.0:
                            cost_items.append({
                                'item_name': item_name,
                                'quantity': 0,
                                'unit_price_yen': unit_price_yen,
                                'total_cost_yen': 0,
                                'cost_type': "local cost"
                            })
                    else:
                        item_name = match.group(1).strip()
                        quantity_str = match.group(2).replace(',', '')
                        unit = match.group(3).lower() if len(match.groups()) >= 3 else ''
                        price_str = match.group(4).replace(',', '')
                        currency = match.group(5).lower() if len(match.groups()) >= 5 else ''
                        
                        # Skip time units
                        if unit in time_units:
                            continue
                        
                        # Skip if item name is too short or looks like a time unit
                        if len(item_name) < 5 or item_name.lower() in time_units:
                            continue
                        
                        quantity = float(quantity_str)
                        price_value = float(price_str)
                        
                        # Convert Rupiah to Yen
                        if 'rp' in currency or (len(currency) == 1 and currency == 'p'):
                            unit_price_yen = price_value / self.RUPIAH_TO_YEN
                        else:
                            unit_price_yen = price_value
                        
                        total_cost_yen = quantity * unit_price_yen
                        
                        # Only add if we have meaningful values
                        if quantity > 0 and unit_price_yen > 0:
                            cost_items.append({
                                'item_name': item_name,
                                'quantity': quantity,
                                'unit_price_yen': unit_price_yen,
                                'total_cost_yen': total_cost_yen,
                                'cost_type': "local cost"
                            })
                except (ValueError, IndexError):
                    continue
        
        return cost_items
