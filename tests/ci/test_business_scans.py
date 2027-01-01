# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Opt-in real PDFium/Tesseract acceptance, with independently authored ground truth."""
import base64
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
import subprocess
import sys
from unittest.mock import patch

from bot.business.fixtures import generate,generate_invoice
from bot.business.processor import process
from bot.business.documents import extract


@unittest.skipUnless(os.environ.get('OLO_BUSINESS_SCAN_ACCEPTANCE')=='1','Run in the processor image with OLO_BUSINESS_SCAN_ACCEPTANCE=1')
class BusinessScanAcceptanceTests(unittest.TestCase):
    def test_declared_image_formats_decode_without_imagemath(self):
        from PIL import Image
        for image_format,media_type in [('PNG','image/png'),('JPEG','image/jpeg')]:
            with self.subTest(format=image_format),io.BytesIO() as output:
                Image.new('RGB',(2,2),'white').save(output,format=image_format)
                document=dict(id='scan',mediaType=media_type,
                              data=base64.b64encode(output.getvalue()).decode())
                with patch('bot.business.documents._ocr',return_value=('decoded',0)) as ocr:
                    sources=extract(document)
                    self.assertEqual('decoded',sources[0].text)
                    self.assertEqual(image_format,ocr.call_args.args[0].format)

    def test_tiff_is_rejected_even_with_a_supported_media_type(self):
        from PIL import Image,UnidentifiedImageError
        with io.BytesIO() as output:
            Image.new('I',(1,1),-2147483648).save(output,format='TIFF')
            raw=output.getvalue()
        for media_type,prefix in [('image/tiff',b''),('image/png',b''),
                                  ('image/jpeg',b''),('image/png',b'\x89PNG\r\n\x1a\n'),
                                  ('image/jpeg',b'\xff\xd8')]:
            with self.subTest(media_type=media_type,prefix=prefix):
                document=dict(id='scan',mediaType=media_type,
                              data=base64.b64encode(prefix+raw).decode())
                with patch('bot.business.documents._ocr') as ocr:
                    with self.assertRaises((ValueError,UnidentifiedImageError)):
                        extract(document)
                    ocr.assert_not_called()

    def test_pillow_integer_image_arithmetic_does_not_crash_the_processor(self):
        # Isolate native arithmetic in a child: an affected library exits with a
        # hardware exception rather than a catchable Python exception.
        result = subprocess.run([sys.executable, '-c', '''
from PIL import Image, ImageMath
left = Image.new('I', (1, 1), -2147483648)
right = Image.new('I', (1, 1), -1)
quotient = ImageMath.lambda_eval(lambda images: images['a'] / images['b'], a=left, b=right)
remainder = ImageMath.lambda_eval(lambda images: images['a'] % images['b'], a=left, b=right)
assert quotient.getpixel((0, 0)) == -2147483648
assert remainder.getpixel((0, 0)) == 0
'''], capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_rotated_raster_pdf_preserves_actual_values_and_unreadable_email(self):
        with tempfile.TemporaryDirectory() as temporary:
            output=Path(temporary)/'ocr';generate(output)
            value=process('ocr',json.loads((output/'ocr-request.json').read_text()))
            truth=json.loads((output/'ocr-ground-truth.json').read_text())
            self.assertEqual(truth,{item['checkId']:item['values'] for item in value['report']['findings']})
            self.assertEqual('needs review',value['report']['findings'][-1]['status'])
            self.assertEqual(3,len(value['sources']))
            self.assertEqual({0,270},{source['rotation'] for source in value['sources']})
            self.assertEqual({'tesseract-eng'},{source['engine'] for source in value['sources']})
            for finding in value['report']['findings']:
                for citation in finding['evidence']:
                    source=next(s for s in value['sources'] if s['sourceId']==citation['sourceId'])
                    self.assertIn(citation['quote'],source['text'])
                    self.assertEqual(source['sha256'],citation['sha256'])

    def test_raster_invoice_reconciles_decimals_discrepancy_and_missing_receipt(self):
        with tempfile.TemporaryDirectory() as temporary:
            output=Path(temporary)/'invoice';generate_invoice(output)
            value=process('invoice',json.loads((output/'invoice-request.json').read_text()))
            truth=json.loads((output/'invoice-ground-truth.json').read_text())
            findings=value['report']['findings']
            self.assertEqual(truth['statuses'],{f['checkId']:f['status'] for f in findings})
            for finding in findings:
                sku=finding['checkId']
                self.assertIn('invoice quantity='+truth['invoiceQuantities'][sku],finding['values'])
                self.assertIn('invoice unitPrice='+truth['invoiceUnitPrices'][sku],finding['values'])
                citations=[e for e in finding['evidence'] if e['engine']=='tesseract-eng']
                self.assertTrue(citations)
                self.assertTrue(any(e['quote'].startswith('Line: '+sku) for e in citations))
                self.assertTrue(all(e['page']==1 and e['sha256']==value['sources'][0]['sha256'] for e in citations))
            self.assertEqual('tesseract-eng',value['sources'][0]['engine'])
