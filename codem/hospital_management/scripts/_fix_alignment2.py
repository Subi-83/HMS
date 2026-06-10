import frappe

def run():
    pf = frappe.get_doc('Print Format', 'Hospital Bill A2B')
    html = pf.html

    # Replace the entire patient/physician row with a proper TABLE-based layout
    # (more reliable than div+table-cell for print)
    old_block = '''<div class="row no-break">
    <div class="col" style="width:50%; padding-left:4px; padding-right:10px;">
      <div class="sect-title">Patient Details</div>'''

    new_block = '''<table class="row no-break" style="border-collapse:separate; border-spacing:14px 0; width:100%; margin-left:-14px;"><tr>
    <td style="width:50%; vertical-align:top; padding:0;">
      <div class="sect-title">Patient Details</div>'''

    if old_block in html:
        html = html.replace(old_block, new_block)
        print("Patient column converted to td")

    # The other column too
    old_col2 = '''<div class="col" style="width:50%; padding-left:10px; border-left:1px solid #e5e7eb;">
      <div class="sect-title">Consulting Physician</div>'''

    new_col2 = '''</td><td style="width:50%; vertical-align:top; padding-left:14px; border-left:1px solid #e5e7eb;">
      <div class="sect-title">Consulting Physician</div>'''

    if old_col2 in html:
        html = html.replace(old_col2, new_col2)
        print("Physician column converted to td")

    # Close the new table structure
    # Original ended with: </div>\n  </div>  (closing the inner col + outer row)
    # We need to find the right closing point and convert to </td></tr></table>
    # The pattern after the physician block ends with:
    #     {% endif %}
    #   </div>     ← closes inner physician col div
    # </div>       ← closes outer row div

    old_close = '''        {% if encounter.chief_complaint %}
          <div class="kv"><b>Complaint:</b> {{ encounter.chief_complaint }}</div>
        {% endif %}
        {% if prescription_name %}
          <div class="kv"><b>Prescription ID:</b> {{ prescription_name }}</div>
        {% endif %}
      {% endif %}
    </div>
  </div>'''

    new_close = '''        {% if encounter.chief_complaint %}
          <div class="kv"><b>Complaint:</b> {{ encounter.chief_complaint }}</div>
        {% endif %}
        {% if prescription_name %}
          <div class="kv"><b>Prescription ID:</b> {{ prescription_name }}</div>
        {% endif %}
      {% endif %}
    </td>
  </tr></table>'''

    if old_close in html:
        html = html.replace(old_close, new_close)
        print("Closing tags converted")

    pf.html = html
    pf.save()
    frappe.db.commit()
    print("\nLayout converted from div+table-cell to proper table")
    print("This should print/render properly with full text visible")
