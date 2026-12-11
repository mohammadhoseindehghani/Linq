# LINQ در سی‌شارپ، از اولین لیست تا گزارش فروش

[نسخهٔ وب آموزش](index.html) · [اجرای مثال‌ها با ‎.NET](#setup)

در این مسیر یاد می‌گیری چطور از یک لیست سؤال بپرسی: «کدام کالاها موجودند؟»، «از هر کالا چه اطلاعاتی لازم دارم؟» و «هر دسته چقدر فروش داشته؟». از یک حلقهٔ ساده شروع می‌کنیم و به ترکیب فیلترها، اتصال چند لیست و ساخت خروجی برای API می‌رسیم.

**مسیر مطالعه**

- [شروع و داده‌های مثال](#setup) · [از حلقه تا LINQ](#first) · [مدل‌های فروشگاه](#models)
- [فیلتر](#filter) · [خروجی مدل و DTO](#projection) · [Delegate](#delegates) · [دو مدل نوشتن پرس‌وجو](#syntax)
- [مرتب‌سازی و صفحه‌بندی](#order) · [جست‌وجو](#elements) · [تجمیع](#aggregate) · [لیست تودرتو](#flatten)
- [گروه‌بندی](#group) · [اتصال](#joins) · [مجموعه‌ها و برابری](#sets) · [ترکیب دنباله‌ها](#compose)
- [زمان اجرا](#execution) · [IQueryable](#queryable) · [پروژهٔ نهایی](#project) · [تمرین‌ها](#practice) · [مرجع سریع](#reference)

## آماده‌سازی و اجرای مثال‌ها
<a id="setup"></a>

برای مطالعه، فایل index.html را در مرورگر باز کن. برای اجرای نمونه‌های C#، یک SDK نسخهٔ ‎.NET 8 یا جدیدتر داشته باش. دستور زیر همهٔ نمونه‌های قابل اجرا را از همین راهنما استخراج می‌کند و در یک پروژهٔ موقت اجرا می‌کند. برای آن Python 3 هم لازم است.

~~~text
python build.py --run
~~~

برای اجرای دستی، یک پروژه با dotnet new console بساز. مثال درس اول مستقل است. برای درس‌هایی که از products، categories یا orders استفاده می‌کنند، اول داده‌های درس «مدل‌های فروشگاه» را در Program.cs بگذار. تعریف recordها باید بعد از تمام دستورهای سطح بالای فایل باشد. پروژهٔ کنسول معمولاً System.Linq را خودکار وارد می‌کند. اگر غیرفعال است، using System.Linq; را بالای فایل اضافه کن.

## اولین پرس‌وجو: از foreach تا Where
<a id="first"></a>

LINQ مخفف Language Integrated Query است. روی لیست‌های داخل حافظه از LINQ to Objects استفاده می‌کنیم. فرض کن از پنج امتیاز، فقط امتیازهای زوج را می‌خواهی. در هر دو بخش، خروجی ۸ و ۱۲ است و لیست scores همان پنج عضو اولیه را دارد.

~~~csharp
var scores = new List<int> { 3, 8, 11, 12, 15 };

var manual = new List<int>();
foreach (int score in scores)
{
    if (score % 2 == 0)
        manual.Add(score);
}

IEnumerable<int> query = scores.Where(score => score % 2 == 0);
List<int> result = query.ToList();
Console.WriteLine(string.Join(", ", manual)); // 8, 12
Console.WriteLine(string.Join(", ", result)); // 8, 12
~~~

در score => score % 2 == 0، سمت چپ ورودی یک‌بار اجرای تابع است. سمت راست یک bool می‌سازد. Where برای هر عضو این سؤال را می‌پرسد و عضوهایی را عبور می‌دهد که پاسخشان true است. IEnumerable<int> یعنی دنباله‌ای از int که می‌شود با foreach پیمایشش کرد. ToList آن دنباله را همان لحظه می‌خواند و نتیجه را در یک لیست تازه می‌گذارد.

## مدل‌های فروشگاه
<a id="models"></a>

هر محصول یک شناسه، دسته، نام، قیمت واحد و تعداد موجود دارد. سفارش شامل چند ردیف است و هر ردیف با ProductId به محصول وصل می‌شود. دستهٔ Office هیچ محصولی ندارد و عمداً برای تمرین اتصال بیرونی در داده‌ها آمده است. decimal و پسوند m را برای قیمت‌ها به کار می‌بریم.

~~~csharp
var products = new List<Product>
{
    new(1, 10, "Keyboard", 80m, 4),
    new(2, 10, "Mouse", 25m, 0),
    new(3, 10, "Monitor", 220m, 2),
    new(4, 20, "Notebook", 8m, 9),
    new(5, 20, "Pen", 3m, 12),
    new(6, null, "Gift Card", 50m, 5)
};
var categories = new List<Category>
{
    new(10, "Tech"), new(20, "Stationery"), new(30, "Office")
};
var orders = new List<Order>
{
    new(101, true, new List<OrderLine> { new(1, 2), new(4, 3) }),
    new(102, true, new List<OrderLine> { new(3, 1), new(5, 4) }),
    new(103, false, new List<OrderLine> { new(2, 1) })
};
~~~

این نوع‌ها را پایین Program.cs تعریف کن. record نوعی با برابری مقداری است و برای مدل‌های سادهٔ مثال مناسب است. علامت ? در int? اجازه می‌دهد محصولی مثل Gift Card دسته نداشته باشد.

~~~csharp
record Product(int Id, int? CategoryId, string Name, decimal Price, int Stock);
record Category(int Id, string Name);
record Order(int Id, bool IsPaid, List<OrderLine> Lines);
record OrderLine(int ProductId, int Quantity);
record ProductDto(int Id, string Title, decimal UnitPrice);
record CategorySalesDto(string Category, int Units, decimal Revenue);
~~~

## فیلتر کردن و ساخت زنجیره
<a id="filter"></a>

Where شکل عضو را حفظ می‌کند. در مثال دوم، خروجی اولین Where به دومین Where می‌رسد و شروط عملاً با && ترکیب می‌شوند. Select شکل عضو را تغییر می‌دهد. اینجا از Product فقط نامش باقی می‌ماند. هر مرحله را با نگاه به نوع ورودی و خروجی بخوان.

~~~csharp
var available = products.Where(p => p.Stock > 0);
var names = available
    .Where(p => p.Price >= 10m && p.Price <= 100m)
    .Select(p => p.Name)
    .ToList();

Console.WriteLine(string.Join(", ", names)); // Keyboard, Gift Card
~~~

وقتی جایگاه عضو لازم است، overload اندیس‌دار از صفر شروع می‌کند. اندیس به دنباله‌ای تعلق دارد که همان مرحله دریافت می‌کند. پس Where((p, index) => ...) بعد از یک فیلتر، اندیس دنبالهٔ فیلترشده را می‌بیند.

~~~csharp
var alternating = products.Where((p, index) => index % 2 == 0);
Console.WriteLine(string.Join(", ", alternating.Select(p => p.Name)));
// Keyboard, Monitor, Pen

var mixed = new object?[] { 12, "pen", null, "book" };
Console.WriteLine(string.Join(", ", mixed.OfType<string>())); // pen, book
~~~

OfType فقط اعضای سازگار با نوع خواسته‌شده را عبور می‌دهد. Cast<string>() تلاش می‌کند همهٔ اعضا را به string تبدیل نوع دهد و در زمان پیمایش برای عدد ۱۲ خطا می‌دهد. Cast متن «۱۲» را به عدد تبدیل نمی‌کند.

## خروجی مدل، نوع ناشناس، Tuple و DTO
<a id="projection"></a>

یک سؤال مشترک را چهار جور پاسخ بده: «کالاهای موجود چه هستند؟». خروجی مدل تمام ویژگی‌های Product را در اختیار کد داخلی می‌گذارد. نوع ناشناس با new { ... } برای خروجی محلی کوتاه است. Tuple چند مقدار را سبک و سریع کنار هم نگه می‌دارد. DTO یک نوع نام‌دار با فیلدهای مشخص برای مرزهایی مثل خروجی یک متد یا پاسخ API است.

~~~csharp
var inStock = products.Where(p => p.Stock > 0);

List<Product> fullModels = inStock.ToList();
var localRows = inStock.Select(p => new { p.Id, Title = p.Name }).ToList();
var pairs = inStock.Select(p => (Title: p.Name, p.Stock)).ToList();
List<ProductDto> dtoRows = inStock
    .Select(p => new ProductDto(p.Id, p.Name, p.Price))
    .ToList();

Console.WriteLine(fullModels[0].Stock);    // 4
Console.WriteLine(localRows[0].Title);    // Keyboard
Console.WriteLine(pairs[0].Stock);        // 4
Console.WriteLine(dtoRows[0].UnitPrice);  // 80
~~~

DTO را با توجه به نیاز مصرف‌کننده تعریف کن. اینجا UnitPrice مفید است و Stock در قرارداد خروجی جایی ندارد. ToList ظرف خروجی را تازه می‌سازد. در خروجی مدل، عناصر همچنان به همان اشیای منبع اشاره می‌کنند و ساخت لیست معادل کپی عمیق نیست.

## Delegate: شرط و تبدیل قابل استفادهٔ مجدد
<a id="delegates"></a>

Delegate نوع یک تابع را توصیف می‌کند. Func<Product, bool> یعنی تابعی با یک ورودی Product و یک خروجی bool. Where همین امضا را برای شرط ساده می‌گیرد. هر چهار شکل زیر شرط یکسانی را بیان می‌کنند. در حالت method group نام متد IsInStock را بدون پرانتز می‌دهیم تا Where خودش آن را برای هر محصول صدا بزند.

~~~csharp
static bool IsInStock(Product p) => p.Stock > 0;

Func<Product, bool> lambda = p => p.Stock > 0;
Func<Product, bool> method = IsInStock;
Func<Product, bool> anonymous = delegate (Product p) { return p.Stock > 0; };
Predicate<Product> listRule = IsInStock;

Console.WriteLine(products.Count(lambda));                    // 5
Console.WriteLine(products.Count(method));                    // 5
Console.WriteLine(products.Count(anonymous));                 // 5
Console.WriteLine(products.FindAll(listRule).Count);           // 5
Console.WriteLine(products.Count(p => listRule(p)));           // 5
~~~

Predicate<Product> هم bool برمی‌گرداند اما نوع Delegate آن مستقل است. List<T>.FindAll آن را مستقیم می‌گیرد و همان لحظه لیست می‌سازد. برای استفاده از آن در Where، آن را داخل لامبدا صدا بزن. Action<T> خروجی ندارد و برای کاری مثل چاپ است. Select به Func نیاز دارد، چون باید مقداری برای عضو خروجی دریافت کند.

~~~csharp
static Func<Product, bool> Rule(decimal minPrice, bool onlyInStock)
    => product => product.Price >= minPrice && (!onlyInStock || product.Stock > 0);

Func<Product, ProductDto> map = p => new ProductDto(p.Id, p.Name, p.Price);
Action<ProductDto> print = dto => Console.WriteLine(dto.Title);
var selected = products.Where(Rule(50m, true)).Select(map);
foreach (var dto in selected)
    print(dto); // Keyboard, Monitor, Gift Card (one per line)
~~~

تابع Rule از پارامترهایش در لامبدا استفاده می‌کند. به این رفتار closure می‌گویند. اگر لامبدا متغیر قابل تغییری در محیط بیرون را بگیرد، مقدار آن متغیر هنگام پیمایش خوانده می‌شود. برای تثبیت یک شرط قابل تغییر، مقدار را جداگانه در متغیری که دیگر تغییر نمی‌دهی ذخیره کن.

## Method Syntax و Query Syntax
<a id="syntax"></a>

دو شکل زیر یک نتیجه دارند. در Query Syntax نامی مثل p به هر عضو داده می‌شود و بعد شرط، ترتیب و خروجی خوانده می‌شوند. کامپایلر آن را به فراخوانی متدها تبدیل می‌کند. می‌توانی نتیجهٔ Query Syntax را هم با ToList، Any یا Take ادامه بدهی.

~~~csharp
var methods = products.Where(p => p.Stock > 0)
    .OrderBy(p => p.Price)
    .Select(p => p.Name);

var query = from p in products
            where p.Stock > 0
            orderby p.Price
            select p.Name;

Console.WriteLine(methods.SequenceEqual(query)); // True
Console.WriteLine(string.Join(", ", query.Take(3))); // Pen, Notebook, Gift Card
~~~

## مرتب‌سازی و صفحه‌بندی
<a id="order"></a>

OrderBy کلید اصلی را تعیین می‌کند و ThenBy فقط در صورت برابر بودن کلید قبلی تصمیم می‌گیرد. استفاده از OrderBy دوم یک مرتب‌سازی اصلی تازه می‌سازد. برای صفحه‌بندی ابتدا ترتیب قطعی بساز، مثلاً با Id یکتا در انتها. Skip تعداد عضوهای ردشده را می‌گیرد و Take اندازهٔ صفحه را تعیین می‌کند.

~~~csharp
int page = 2;
int pageSize = 2;
var pageRows = products
    .OrderByDescending(p => p.Stock > 0)
    .ThenBy(p => p.Price)
    .ThenBy(p => p.Id)
    .Skip((page - 1) * pageSize)
    .Take(pageSize)
    .Select(p => p.Name);

Console.WriteLine(string.Join(", ", pageRows)); // Gift Card, Keyboard
~~~

برای ورودی واقعی، page و pageSize را پیش از محاسبه اعتبارسنجی کن. TakeWhile و SkipWhile به شرط روی ابتدای دنباله وابسته‌اند. نمونهٔ بعدی در ۲ متوقف می‌شود و ۹ را هم بررسی نمی‌کند.

~~~csharp
var values = new[] { 5, 6, 2, 9 };
Console.WriteLine(string.Join(", ", values.TakeWhile(n => n >= 5))); // 5, 6
Console.WriteLine(string.Join(", ", values.SkipWhile(n => n >= 5))); // 2, 9
~~~

## جست‌وجو، عضویت و انتخاب یک عضو
<a id="elements"></a>

Any می‌پرسد آیا دست‌کم یک تطابق وجود دارد. All می‌پرسد آیا مورد نقض وجود ندارد، پس برای فهرست خالی true است. Contains وقتی مفید است که دنبال یک مقدار مشخص هستی. FirstOrDefault در نبود تطابق مقدار پیش‌فرض می‌دهد. SingleOrDefault علاوه بر پوشش نبودن، در صورت بیش از یک تطابق خطا می‌دهد و برای بیان انتظار یکتایی مناسب است.

~~~csharp
Console.WriteLine(products.Any(p => p.Stock == 0));       // True
Console.WriteLine(products.All(p => p.Price > 0));        // True
Console.WriteLine(new[] { 10, 20 }.Contains(30));          // False
Console.WriteLine(Array.Empty<int>().All(n => n > 0));   // True

var missing = products.FirstOrDefault(p => p.Id == 999);
Console.WriteLine(missing?.Name ?? "Unknown");           // Unknown
Console.WriteLine(products.Single(p => p.Id == 3).Name); // Monitor
Console.WriteLine(products.Last().Name);                 // Gift Card
Console.WriteLine(products.ElementAt(1).Name);            // Mouse
~~~

First و Last در ورودی خالی و Single در صفر یا بیش از یک تطابق خطا می‌دهند. ElementAt در اندیس نامعتبر خطا می‌دهد و ElementAtOrDefault مقدار پیش‌فرض می‌دهد. صفر برای int ممکن است دادهٔ واقعی باشد. برای تشخیص نبود مقدار، خروجی را به int? تبدیل کن یا پیش‌فرض مشخصی را صریح بفرست.

~~~csharp
int? even = new[] { 1, 3 }.Where(n => n % 2 == 0)
    .Select(n => (int?)n).FirstOrDefault();
Console.WriteLine(even?.ToString() ?? "No match"); // No match
~~~

## تجمیع: شمارش، مجموع، میانگین و Aggregate
<a id="aggregate"></a>

Count تعداد اعضا را می‌دهد. Sum(p => p.Stock) واحدهای موجود را جمع می‌کند و Sum(p => p.Price * p.Stock) ارزش موجودی را حساب می‌کند. Min و Max مقدار را می‌دهند و MinBy و MaxBy خود عضو را بر اساس کلید برمی‌گردانند. Aggregate زمانی مفید است که یک مقدار اولیه و قانون به‌روزرسانی سفارشی داری.

~~~csharp
Console.WriteLine(products.Count(p => p.Stock > 0));        // 5
Console.WriteLine(products.Sum(p => p.Stock));              // 32
Console.WriteLine(products.Sum(p => p.Price * p.Stock));    // 1118
Console.WriteLine(products.MaxBy(p => p.Price)?.Name);       // Monitor
Console.WriteLine(new[] { 3, 6, 9 }.Average());             // 6
Console.WriteLine(new[] { 2, 3, 4 }.Aggregate(1, (total, n) => total * n)); // 24
~~~

Average روی دنبالهٔ خالی از عددهای غیرnullable خطا می‌دهد. با انتخاب decimal?، ورودی خالی یا تماماً null میانگین null می‌دهد. Sum روی دنبالهٔ عددی خالی صفر می‌دهد. Aggregate بدون مقدار اولیه برای دنبالهٔ خالی خطا می‌دهد.

~~~csharp
decimal? average = products.Where(p => p.Stock > 100)
    .Average(p => (decimal?)p.Price);
Console.WriteLine(average?.ToString() ?? "No data"); // No data
~~~

## لیست‌های تودرتو و SelectMany
<a id="flatten"></a>

Select برای هر سفارش یک List<OrderLine> می‌دهد. SelectMany همهٔ ردیف‌های سفارش‌ها را در یک دنبالهٔ OrderLine قرار می‌دهد. با overload دوم می‌توانی هنگام مسطح‌سازی، شناسهٔ سفارش والد را هم نگه داری.

~~~csharp
var paid = orders.Where(o => o.IsPaid);
IEnumerable<List<OrderLine>> nested = paid.Select(o => o.Lines);
IEnumerable<OrderLine> flat = paid.SelectMany(o => o.Lines);
var withOrder = paid.SelectMany(o => o.Lines,
    (order, line) => new { OrderId = order.Id, line.ProductId, line.Quantity });

Console.WriteLine(nested.Count()); // 2 paid orders
Console.WriteLine(flat.Sum(line => line.Quantity)); // 10 units
Console.WriteLine(string.Join(", ", withOrder.Select(row => row.OrderId)));
// 101, 101, 102, 102
~~~

## گروه‌بندی و جست‌وجو با کلید
<a id="group"></a>

نتیجهٔ GroupBy دنباله‌ای از گروه‌هاست. هر گروه یک Key دارد و خودش قابل پیمایش است. در مثال اول کلید nullable است، پس کالاهای بدون دسته هم گروه خودشان را دارند. ToLookup داده را همان لحظه در ساختاری با چند عضو به‌ازای هر کلید آماده می‌کند. ToDictionary هر کلید را به یک مقدار وصل می‌کند و کلید تکراری خطا می‌دهد.

~~~csharp
var summary = products.GroupBy(p => p.CategoryId)
    .Select(g => new { Category = g.Key, Products = g.Count(), Stock = g.Sum(p => p.Stock) });

foreach (var row in summary)
    Console.WriteLine($"{row.Category?.ToString() ?? "None"}: {row.Products}, {row.Stock}");
// 10: 3, 6
// 20: 2, 21
// None: 1, 5

var categoryLookup = products.ToLookup(p => p.CategoryId);
Console.WriteLine(categoryLookup[30].Count()); // 0

var byId = products.ToDictionary(p => p.Id);
Console.WriteLine(byId.TryGetValue(3, out var match) ? match.Name : "Unknown"); // Monitor
~~~

## اتصال داخلی، گروهی و بیرونی
<a id="joins"></a>

Join برای هر جفت با کلید برابر یک نتیجه می‌دهد. اینجا پنج محصول دسته پیدا می‌کنند. GroupJoin برای هر عضو سمت بیرونی یک گروه از تطابق‌های سمت داخلی می‌دهد. با DefaultIfEmpty و مسطح کردن گروه، دستهٔ بدون کالا هم در خروجی می‌ماند.

~~~csharp
var inner = products.Join(categories,
    p => p.CategoryId, c => (int?)c.Id,
    (p, c) => new { Product = p.Name, Category = c.Name });

var counts = categories.GroupJoin(products,
    c => (int?)c.Id, p => p.CategoryId,
    (c, group) => new { c.Name, Count = group.Count() });

var left = from c in categories
           join p in products on (int?)c.Id equals p.CategoryId into items
           from p in items.DefaultIfEmpty()
           select new { Category = c.Name, Product = p?.Name ?? "No product" };

Console.WriteLine(inner.Count()); // 5
Console.WriteLine(string.Join(", ", counts.Select(row => $"{row.Name}={row.Count}")));
// Tech=3, Stationery=2, Office=0
Console.WriteLine(left.Last()); // { Category = Office, Product = No product }
~~~

سمت چپ اتصال تعیین می‌کند کدام رکورد حتی وقتی تطابق ندارد بماند. برای حفظ Gift Card، باید محصولات را در سمت چپ قرار دهی. اگر کلیدی در هر دو سمت تکرار شود، Join همهٔ جفت‌های متناظر را تولید می‌کند. برای کلید مرکب در Query Syntax، می‌توانی دو نوع ناشناس با نام، ترتیب و نوع ویژگی‌های یکسان بسازی.

## مجموعه‌ها، برابری و ترکیب دنباله‌ها
<a id="sets"></a>

Concat هر دو دنباله را پشت سر هم می‌گذارد و تکرارها باقی می‌مانند. Union اجتماع، Intersect اشتراک و Except اختلاف از سمت چپ را به شکل متمایز می‌دهند. SequenceEqual هم تعداد و هم ترتیب عناصر را مقایسه می‌کند.

~~~csharp
var a = new[] { 1, 2, 2, 3 };
var b = new[] { 2, 4 };
Console.WriteLine(string.Join(", ", a.Concat(b)));    // 1, 2, 2, 3, 2, 4
Console.WriteLine(string.Join(", ", a.Union(b)));     // 1, 2, 3, 4
Console.WriteLine(string.Join(", ", a.Intersect(b))); // 2
Console.WriteLine(string.Join(", ", a.Except(b)));    // 1, 3
Console.WriteLine(new[] { 1, 2 }.SequenceEqual(new[] { 2, 1 })); // False

var labels = new[] { "Tech", "TECH", "Office" };
Console.WriteLine(string.Join(", ", labels.Distinct(StringComparer.OrdinalIgnoreCase)));
// Tech, Office

var duplicateRows = products.Concat(products.Take(2));
Console.WriteLine(duplicateRows.DistinctBy(p => p.Id).Count()); // 6
~~~

برای حذف تکرار با یک کلید تجاری، مثل شناسهٔ محصول، DistinctBy خواناست. وقتی مقایسهٔ کل شیء مهم است، برابری پیش‌فرض نوع را بشناس. record بر اساس مقادیر اعضایش مقایسه می‌شود و یک class معمولی بدون تعریف برابری معمولاً با هویت مرجع مقایسه می‌شود.

## ساخت، بسته‌بندی و جفت‌کردن داده‌ها
<a id="compose"></a>

Range عددهای متوالی می‌سازد و آرگومان دومش تعداد است. Repeat یک مقدار را به تعداد خواسته‌شده تکرار می‌کند. Empty نمونهٔ خالیِ نوع مشخص می‌دهد. Append و Prepend یک عضو اضافه می‌کنند و منبع را تغییر نمی‌دهند. Chunk گروه‌های آرایه‌ای با اندازهٔ حداکثر تعیین‌شده می‌سازد. Zip اعضای هم‌اندیس را جفت می‌کند و با پایان دنبالهٔ کوتاه‌تر می‌ایستد.

~~~csharp
Console.WriteLine(string.Join(", ", Enumerable.Range(5, 3))); // 5, 6, 7
Console.WriteLine(string.Join(", ", Enumerable.Repeat("new", 2))); // new, new
Console.WriteLine(string.Join(", ", Enumerable.Empty<int>().Append(2).Prepend(1))); // 1, 2

foreach (int[] batch in Enumerable.Range(1, 5).Chunk(2))
    Console.WriteLine(string.Join(", ", batch)); // 1, 2 / 3, 4 / 5

var zipped = new[] { "A", "B", "C" }.Zip(new[] { 10, 20 },
    (name, score) => $"{name}={score}");
Console.WriteLine(string.Join(", ", zipped)); // A=10, B=20
~~~

## زمان اجرا، تغییر منبع و هزینهٔ پیمایش
<a id="execution"></a>

مرحلهٔ تعریف پرس‌وجو را از خواندن نتیجه جدا کن. Where و Select معمولاً معوق و جریانی‌اند، یعنی می‌توانند یکی‌یکی نتیجه بدهند. OrderBy معوق است، ولی برای مرتب‌سازی معمول باید داده‌ها را قبل از تولید خروجی مرتب کند. GroupBy هم برای ساخت گروه‌ها داده‌ها را می‌خواند. Any و Count همان موقع پاسخ می‌دهند و ToList و ToArray همان موقع نتیجه را ذخیره می‌کنند.

~~~csharp
var values = new List<int> { 2, 5, 8 };
var deferred = values.Where(n => n % 2 == 0);
var snapshot = deferred.ToList();

values.Add(10);
Console.WriteLine(string.Join(", ", deferred)); // 2, 8, 10
Console.WriteLine(string.Join(", ", snapshot)); // 2, 8
~~~

هر پیمایش دوباره می‌تواند شرط‌ها را دوباره اجرا کند. اگر هم تعداد و هم خود داده‌ها لازم‌اند و منبع گران است، یک بار ToList بزن و از Count همان لیست استفاده کن. اگر فقط وجود یک عضو مهم است، Any قصدت را مستقیم بیان می‌کند. فیلترهای مستقل را پیش از مرتب‌سازی یا اتصال اعمال کن تا حجم داده کمتر شود. تغییر List<T> حین پیمایش فعال می‌تواند پیمایش را نامعتبر و باعث خطا شود.

## از IEnumerable تا IQueryable
<a id="queryable"></a>

برای List<T> بدنهٔ Func به‌صورت کد .NET روی اشیای حافظه اجرا می‌شود. در IQueryable<T>، اپراتورهایی مثل Where معمولاً Expression<Func<T, bool>> می‌گیرند. این ساختار به فراهم‌کننده اجازه می‌دهد بدنهٔ شرط را بخواند و در صورت پشتیبانی به زبان مقصد، مثل SQL، ترجمه کند.

~~~csharp
System.Linq.Expressions.Expression<Func<Product, bool>> rule = p => p.Stock > 0;
IQueryable<Product> queryable = products.AsQueryable();
var query = queryable.Where(rule).Select(p => p.Name);
Console.WriteLine(query.Count()); // 5; still in memory
~~~

AsQueryable روی یک List ارتباط پایگاه داده ایجاد نمی‌کند. در EF Core بهتر است فیلتر، مرتب‌سازی و انتخاب ستون‌های DTO تا جایی که قابل ترجمه‌اند قبل از دریافت خروجی اجرا شوند. ToList داده را دریافت و ذخیره می‌کند. AsEnumerable مرز استفاده از اپراتورهای LINQ to Objects را مشخص می‌کند و خودش داده را همان لحظه دریافت نمی‌کند. رفتار ترجمه را با فراهم‌کنندهٔ واقعی بررسی کن.

## پروژهٔ نهایی: گزارش فروش به تفکیک دسته
<a id="project"></a>

می‌خواهیم از سفارش‌های پرداخت‌شده، تعداد واحد و درآمد هر دسته را پیدا کنیم. زنجیره را مرحله‌به‌مرحله بساز. ابتدا سفارش‌های معتبر، بعد ردیف‌ها، سپس اتصال به محصولات، گروه‌بندی و در پایان DTO گزارش. برای این تمرین قیمت از کاتالوگ خوانده می‌شود. در سیستم واقعی قیمت زمان خرید باید در ردیف سفارش ثبت شده باشد تا تغییر قیمت گزارش گذشته را عوض نکند.

~~~csharp
var categoryNames = categories.ToDictionary(c => c.Id, c => c.Name);

var report = orders
    .Where(o => o.IsPaid)
    .SelectMany(o => o.Lines)
    .Join(products, line => line.ProductId, product => product.Id,
        (line, product) => new { product.CategoryId, line.Quantity,
                                  Revenue = line.Quantity * product.Price })
    .GroupBy(row => row.CategoryId)
    .Select(group =>
    {
        string name = group.Key is int id && categoryNames.TryGetValue(id, out var title)
            ? title : "Uncategorized";
        return new CategorySalesDto(name, group.Sum(row => row.Quantity),
            group.Sum(row => row.Revenue));
    })
    .OrderByDescending(row => row.Revenue)
    .ThenBy(row => row.Category, StringComparer.Ordinal)
    .ToList();

foreach (var row in report)
    Console.WriteLine($"{row.Category}: {row.Units} units, {row.Revenue}");
// Tech: 3 units, 380
// Stationery: 7 units, 36
~~~

در این گزارش Join ردیف بدون محصول متناظر را کنار می‌گذارد. اگر سفارش با محصول حذف‌شده باید در گزارش بماند، اطلاعات تاریخی لازم را در ردیف سفارش نگه دار یا آن را با اتصال بیرونی و قواعد مشخص گزارش کن. دستهٔ Office هم چون فروش ندارد در گزارش دیده نمی‌شود. تمرین آخر همین رفتار را تغییر می‌دهد.

## تمرین با پاسخ
<a id="practice"></a>

<details>
<summary>تمرین پایه · نام کالاهای موجود با قیمت کمتر از ۵۰</summary>

ابتدا پیش‌بینی کن کدام کالاها باقی می‌مانند. دو شرط مستقل داریم و خروجی فقط نام است.

~~~csharp
var names = products.Where(p => p.Stock > 0 && p.Price < 50m)
    .OrderBy(p => p.Price)
    .Select(p => p.Name);
Console.WriteLine(string.Join(", ", names)); // Pen, Notebook
~~~

</details>

<details>
<summary>تمرین میانی · گران‌ترین کالا را به DTO تبدیل کن</summary>

اگر لیست خالی باشد خروجی باید null باشد. MaxBy مدل را انتخاب می‌کند و تبدیل DTO فقط وقتی انجام می‌شود که مدل پیدا شده باشد.

~~~csharp
var mostExpensive = products.MaxBy(p => p.Price);
ProductDto? dto = mostExpensive is null
    ? null
    : new ProductDto(mostExpensive.Id, mostExpensive.Name, mostExpensive.Price);
Console.WriteLine(dto?.Title ?? "No data"); // Monitor
~~~

</details>

<details>
<summary>تمرین پیشرفته · دسته‌های بدون فروش را هم نشان بده</summary>

تعداد واحد فروخته‌شده را به ازای شناسهٔ دسته در Lookup ذخیره کن. Sum روی گروه خالی صفر می‌دهد، پس Office هم یک ردیف خواهد داشت.

~~~csharp
var unitsByCategory = orders.Where(o => o.IsPaid)
    .SelectMany(o => o.Lines)
    .Join(products, line => line.ProductId, p => p.Id,
        (line, p) => new { p.CategoryId, line.Quantity })
    .ToLookup(row => row.CategoryId, row => row.Quantity);

foreach (var category in categories)
    Console.WriteLine($"{category.Name}: {unitsByCategory[category.Id].Sum()}");
// Tech: 3
// Stationery: 7
// Office: 0
~~~

</details>

## منابع و انتخاب سریع متد
<a id="reference"></a>

- اگر می‌خواهی بعضی ردیف‌ها بمانند، Where. اگر می‌خواهی شکل خروجی عوض شود، Select. اگر هر عضو چند خروجی دارد و یک دنباله می‌خواهی، SelectMany.
- اگر دنبال پاسخ بله یا خیر هستی، Any یا All. برای انتخاب یک عضو، اول مشخص کن انتظار «اولین» داری یا «دقیقاً یکی».
- برای گروه‌بندی تحلیلی، GroupBy. برای دسترسی چندباره با کلید، ToLookup یا ToDictionary بر اساس تعداد مقدار برای هر کلید.
- برای ترکیب دو لیست، ابتدا مشخص کن کدام کلیدها باید بمانند. برای مقایسهٔ مجموعه‌ها، Union، Intersect یا Except.
- [راهنمای عملگرهای LINQ در Microsoft Learn](https://learn.microsoft.com/en-us/dotnet/csharp/programming-guide/concepts/linq/basic-linq-query-operations)
- [جدول اجرای فوری، معوق و جریانی در Microsoft Learn](https://learn.microsoft.com/en-us/dotnet/csharp/programming-guide/concepts/linq/classification-of-standard-query-operators-by-manner-of-execution)
- [ساخت و ترکیب پرس‌وجو در Microsoft Learn](https://learn.microsoft.com/en-us/dotnet/csharp/linq/get-started/write-linq-queries)
