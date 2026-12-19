"""Páginas legales. El texto legal no se modifica sin revisión."""
from ..config import IMG
from ..negocio import *
from ..componentes import *
from ..seo import *

PAGINAS = {}

CONTACTO = f"<p>{NOMBRE}<br>{DIRECCION['calle']}, {DIRECCION['ciudad']}, {DIRECCION['estado']} {DIRECCION['codigo_postal']}<br>Phone: <a href=\"tel:{TEL}\">{TEL_TXT}</a><br>Email: <a href=\"mailto:{CORREO}\">{CORREO}</a></p>"

PAGINAS["/privacy-policy"] = ("Privacy Policy | Gallardo Landscaping, LLC", "How Gallardo Landscaping, LLC collects, uses and protects your personal information.",
    f"""<section class="page-h"><div class="wrap"><h1>Privacy Policy</h1><p>Last updated: December 19, 2026</p></div></section>
<section class="s"><div class="wrap legal">
<p>This Privacy Policy explains how {NOMBRE} ("Gallardo Landscaping," "we," "us") collects, uses and protects your personal information when you visit our website, request a quote, use our services or receive text messages from us.</p>
<h2>Information we collect</h2><ul><li>Contact details you give us: name, phone number, email address and service address.</li>
<li>Information about your property and the services you request, including notes and photos taken during estimates and service visits.</li>
<li>Records of quotes, appointments, invoices and payments.</li><li>Your text message preferences, including whether you agreed to receive texts and any opt-out requests.</li></ul>
<h2>How we use your information</h2><ul><li>To prepare quotes, schedule and perform services, and send invoices and receipts.</li>
<li>To contact you about appointments, schedule changes, quotes, invoices, payments and service updates.</li>
<li>To send occasional offers and seasonal service announcements, only if you agreed to receive them.</li><li>To improve our services and keep accurate business records.</li></ul>
<h2>Text messages (SMS)</h2><p>If you agree to receive text messages from Gallardo Landscaping, we use your phone number to send the messages described in our <a href="/terms-and-conditions/">Terms &amp; Conditions</a>. You can reply STOP at any time to stop receiving texts, or HELP for help. Message and data rates may apply.</p>
<p>We do not sell or share your SMS opt-in data or personal information with third parties for marketing purposes.</p>
<h2>Website analytics and cookies</h2><p>We use Google Analytics 4, a web analytics service provided by Google LLC, to understand how visitors use our website so we can improve it. Google Analytics uses cookies and similar technologies to collect information such as the pages you visit, how long you stay, the links and buttons you click (for example, our phone number or the estimate button), the type of device and browser you use, and your approximate location (city or region).</p>
<ul><li>We do not send your name, phone number, email address, street address or the contents of any form to Google Analytics.</li>
<li>Google Signals and advertising personalization are turned off for our website, and we do not use Google Analytics data for advertising.</li>
<li>Before your visit is measured, our website removes any extra information from the page address (for example, an email address or phone number someone may have added to a link). We only keep standard campaign tags, such as utm_source, and only when they do not contain personal information.</li>
<li>If your browser sends a Global Privacy Control (GPC) signal, our website does not load Google Analytics.</li></ul>
<h3>Cookie Preferences</h3><p>Google Analytics is on by default. You can turn it off or back on at any time with the "Cookie Preferences" link at the bottom of every page. If you turn analytics off, our website stops loading Google Analytics and sending measurement data, and removes the Google Analytics cookies that our website can access (cookies whose names begin with _ga, _gid or _gat). Your choice is saved in your browser's local storage and respected on future visits from the same browser and device. If you clear your browser data, use a different browser or device, or browse in a private window, you will need to make your choice again. When a Global Privacy Control signal is present, analytics stay off and cannot be turned on from Cookie Preferences.</p>
<p>You can also block or delete cookies in your browser settings, or install the <a href="https://tools.google.com/dlpage/gaoptout" rel="noopener">Google Analytics Opt-out Browser Add-on</a>.</p>
<p>Our estimate request form is provided by our scheduling software. The information you enter there is used to respond to your request, as described in this policy. Learn how Google uses information from sites that use its services at <a href="https://policies.google.com/technologies/partner-sites" rel="noopener">policies.google.com/technologies/partner-sites</a>.</p>
<h2>How we share information</h2><p>We do not sell your personal information. We share it only with service providers that help us run our business, such as our scheduling software, payment processors and text message and email providers, and only so they can provide those services to us. We may also share information when required by law.</p>
<h2>How we protect your information</h2><p>We use reasonable safeguards to protect your information. Access is limited to our staff and service providers who need it to serve you.</p>
<h2>Your choices</h2><p>You can ask us to update or delete your contact information, or stop receiving texts or emails, at any time by contacting us.</p>
<h2>Contact us</h2>{CONTACTO}
</div></section>""", "")

PAGINAS["/terms-and-conditions"] = ("Terms & Conditions | Gallardo Landscaping, LLC", "Terms & Conditions, including SMS terms, for Gallardo Landscaping, LLC.",
    f"""<section class="page-h"><div class="wrap"><h1>Terms &amp; Conditions</h1><p>Last updated: December 18, 2026</p></div></section>
<section class="s"><div class="wrap legal">
<p>These Terms &amp; Conditions apply to the website, quotes, services and text messages of {NOMBRE} ("Gallardo Landscaping," "we," "us"), a landscaping and lawn care company serving Chester County, PA and New Castle County, DE.</p>
<h2>Quotes and services</h2><p>Quotes are valid for the period stated on each quote. Services are scheduled after you approve a quote and pay any required deposit. Schedules may change due to weather or other conditions; we will let you know when a visit moves.</p>
<h2>Payments</h2><p>Invoices are due as stated on each invoice. If you save a card with us for automatic payment, you authorize Gallardo Landscaping to charge that card for completed services.</p>
<h2>SMS Terms</h2><ul>
<li><b>Program:</b> Gallardo Landscaping sends text messages about appointments and schedule changes, quotes, invoices, payment reminders, service updates, and occasional offers and seasonal service announcements.</li>
<li><b>Consent:</b> You receive service texts only if you checked the service text message box on our estimate request form, and marketing texts only if you checked the separate marketing text message box. Each consent is optional and is not a condition of purchase.</li>
<li><b>Message frequency:</b> Message frequency varies.</li><li><b>Costs:</b> Message and data rates may apply.</li>
<li><b>Opt out:</b> Reply STOP to any message to stop receiving texts. You will receive one message confirming you have been unsubscribed.</li>
<li><b>Help:</b> Reply HELP for help, or contact us at {TEL_TXT} or {CORREO}.</li>
<li><b>Carriers:</b> Carriers are not liable for delayed or undelivered messages.</li>
<li><b>Privacy:</b> We do not sell or share your SMS opt-in data or personal information with third parties for marketing purposes. See our <a href="/privacy-policy/">Privacy Policy</a>.</li></ul>
<h2>Changes to these terms</h2><p>We may update these Terms &amp; Conditions. The date at the top shows the latest version.</p>
<h2>Contact us</h2>{CONTACTO}
</div></section>""", "")
