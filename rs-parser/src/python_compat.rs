use pyo3::prelude::*;
use pyo3::types::PyList;
use crate::ast;

/// Python-compatible Identifier class
#[pyclass(name = "Identifier")]
pub struct PyIdentifier {
    #[pyo3(get, set)]
    pub ident: String,
}

#[pymethods]
impl PyIdentifier {
    #[new]
    fn new(ident: String) -> Self {
        PyIdentifier { ident }
    }

    fn __str__(&self) -> String {
        self.ident.clone()
    }

    fn __repr__(&self) -> String {
        format!("Identifier(ident: '{}')", self.ident)
    }

    #[pyo3(signature = (_translator=None))]
    fn human_readable(&self, _translator: Option<PyObject>) -> String {
        self.ident.clone()
    }
}

/// Python-compatible SiUnit class
#[pyclass(name = "SiUnit")]
pub struct PySiUnit {
    #[pyo3(get, set)]
    pub prefix: Option<String>,
    #[pyo3(get, set)]
    pub unit: String,
}

#[pymethods]
impl PySiUnit {
    #[new]
    #[pyo3(signature = (unit, prefix=None))]
    fn new(unit: String, prefix: Option<String>) -> Self {
        PySiUnit { prefix, unit }
    }

    fn __str__(&self) -> String {
        match &self.prefix {
            Some(p) => format!("{}{}", p, self.unit),
            None => self.unit.clone(),
        }
    }

    fn __repr__(&self) -> String {
        format!("SiUnit(prefix: {:?}, unit: '{}')", self.prefix, self.unit)
    }

    #[pyo3(signature = (_translator=None))]
    fn human_readable(&self, _translator: Option<PyObject>) -> String {
        self.__str__()
    }
}

/// Python-compatible TimeUnit class
#[pyclass(name = "TimeUnit")]
pub struct PyTimeUnit {
    #[pyo3(get, set)]
    pub unit: String,
}

#[pymethods]
impl PyTimeUnit {
    #[new]
    fn new(unit: String) -> Self {
        PyTimeUnit { unit }
    }

    fn __str__(&self) -> String {
        self.unit.clone()
    }

    fn __repr__(&self) -> String {
        format!("TimeUnit(unit: '{}')", self.unit)
    }

    #[pyo3(signature = (_translator=None))]
    fn human_readable(&self, _translator: Option<PyObject>) -> String {
        self.unit.clone()
    }
}

/// Python-compatible Unit class (wrapper for SiUnit or TimeUnit)
#[pyclass(name = "Unit")]
pub struct PyUnit {
    #[pyo3(get, set)]
    pub unit: PyObject,
}

#[pymethods]
impl PyUnit {
    #[new]
    fn new(unit: PyObject) -> Self {
        PyUnit { unit }
    }

    fn __str__(&self, py: Python) -> PyResult<String> {
        // Call __str__ on the wrapped unit
        let str_method = self.unit.getattr(py, "__str__")?;
        let result = str_method.call0(py)?;
        result.extract(py)
    }

    fn __repr__(&self, py: Python) -> PyResult<String> {
        let unit_repr = self.unit.call_method0(py, "__repr__")?;
        let unit_str: String = unit_repr.extract(py)?;
        Ok(format!("Unit(unit: {})", unit_str))
    }

    #[pyo3(signature = (_translator=None))]
    fn human_readable(&self, py: Python, _translator: Option<PyObject>) -> PyResult<String> {
        self.__str__(py)
    }
}

/// Python-compatible Number class
#[pyclass(name = "Number")]
pub struct PyNumber {
    #[pyo3(get, set)]
    pub number: f64,
    #[pyo3(get, set)]
    pub unit: Option<Py<PyUnit>>,
}

#[pymethods]
impl PyNumber {
    #[new]
    #[pyo3(signature = (number, unit=None))]
    fn new(number: f64, unit: Option<Py<PyUnit>>) -> Self {
        PyNumber { number, unit }
    }

    fn __str__(&self, py: Python) -> PyResult<String> {
        match &self.unit {
            Some(u) => {
                let unit_str = u.borrow(py).__str__(py)?;
                Ok(format!("{} {}", self.number, unit_str))
            }
            None => Ok(self.number.to_string()),
        }
    }

    fn __repr__(&self) -> String {
        format!("Number(number: {}, unit: {:?})", self.number, self.unit.is_some())
    }

    #[pyo3(signature = (_translator=None))]
    fn human_readable(&self, py: Python, _translator: Option<PyObject>) -> PyResult<String> {
        self.__str__(py)
    }
}

/// Python-compatible Boolean class
#[pyclass(name = "Boolean")]
pub struct PyBoolean {
    #[pyo3(get, set)]
    pub val: bool,
}

#[pymethods]
impl PyBoolean {
    #[new]
    fn new(val: bool) -> Self {
        PyBoolean { val }
    }

    fn __str__(&self) -> String {
        self.val.to_string()
    }

    fn __repr__(&self) -> String {
        format!("Boolean(value: {})", self.val)
    }

    #[pyo3(signature = (_translator=None))]
    fn human_readable(&self, _translator: Option<PyObject>) -> String {
        if self.val { "true" } else { "false" }.to_string()
    }

    #[getter]
    fn value(&self) -> bool {
        self.val
    }

    #[getter]
    fn number(&self) -> f64 {
        if self.val { 1.0 } else { 0.0 }
    }
}

/// Python-compatible FunctionCall class
#[pyclass(name = "FunctionCall")]
pub struct PyFunctionCall {
    #[pyo3(get, set)]
    pub name: String,
    #[pyo3(get, set)]
    pub args: Py<PyList>,
}

#[pymethods]
impl PyFunctionCall {
    #[new]
    fn new(name: String, args: Py<PyList>) -> Self {
        PyFunctionCall { name, args }
    }

    fn __str__(&self, py: Python) -> PyResult<String> {
        let args_list = self.args.bind(py);
        let mut arg_strs = Vec::new();
        for arg in args_list.iter() {
            let arg_str = if let Ok(s) = arg.call_method0("__str__") {
                s.extract::<String>()?
            } else {
                format!("{:?}", arg)
            };
            arg_strs.push(arg_str);
        }
        Ok(format!("{}({})", self.name, arg_strs.join(", ")))
    }

    fn __repr__(&self, py: Python) -> PyResult<String> {
        let args_list = self.args.bind(py);
        Ok(format!("FunctionCall(name='{}', args={:?})", self.name, args_list.len()))
    }

    #[pyo3(signature = (_translator=None))]
    fn human_readable(&self, py: Python, _translator: Option<PyObject>) -> PyResult<String> {
        self.__str__(py)
    }
}

/// Python-compatible Expression class
#[pyclass(name = "Expression")]
pub struct PyExpression {
    #[pyo3(get, set)]
    pub a: PyObject,
    #[pyo3(get, set)]
    pub op: Option<String>,
    #[pyo3(get, set)]
    pub b: Option<PyObject>,
}

#[pymethods]
impl PyExpression {
    #[new]
    #[pyo3(signature = (a, op=None, b=None))]
    fn new(a: PyObject, op: Option<String>, b: Option<PyObject>) -> Self {
        PyExpression { a, op, b }
    }

    fn __str__(&self, py: Python) -> PyResult<String> {
        let a_str = self.a.call_method0(py, "__str__")?.extract::<String>(py)?;
        match (&self.op, &self.b) {
            (Some(op), Some(b)) => {
                let b_str = b.call_method0(py, "__str__")?.extract::<String>(py)?;
                Ok(format!("{} {} {}", a_str, op, b_str))
            }
            _ => Ok(a_str),
        }
    }

    fn __repr__(&self) -> String {
        match (&self.op, &self.b) {
            (Some(op), Some(_)) => format!("Expression(a: ..., op: {}, b: ...)", op),
            _ => "Expression(a: ...)".to_string(),
        }
    }

    #[pyo3(signature = (_translator=None))]
    fn human_readable(&self, py: Python, _translator: Option<PyObject>) -> PyResult<String> {
        self.__str__(py)
    }
}

/// Python-compatible UnaryExpression class
#[pyclass(name = "UnaryExpression")]
pub struct PyUnaryExpression {
    #[pyo3(get, set)]
    pub op: String,
    #[pyo3(get, set)]
    pub operand: PyObject,
}

#[pymethods]
impl PyUnaryExpression {
    #[new]
    fn new(op: String, operand: PyObject) -> Self {
        PyUnaryExpression { op, operand }
    }

    fn __str__(&self, py: Python) -> PyResult<String> {
        let operand_str = self.operand.call_method0(py, "__str__")?.extract::<String>(py)?;
        Ok(format!("{} {}", self.op, operand_str))
    }

    fn __repr__(&self) -> String {
        format!("UnaryExpression(op: '{}', operand: ...)", self.op)
    }

    #[pyo3(signature = (_translator=None))]
    fn human_readable(&self, py: Python, _translator: Option<PyObject>) -> PyResult<String> {
        self.__str__(py)
    }
}

/// Python-compatible Rule class
#[pyclass(name = "Rule")]
pub struct PyRule {
    #[pyo3(get, set)]
    pub ident: Py<PyIdentifier>,
    #[pyo3(get, set)]
    pub expr: Py<PyExpression>,
}

#[pymethods]
impl PyRule {
    #[new]
    fn new(ident: Py<PyIdentifier>, expr: Py<PyExpression>) -> Self {
        PyRule { ident, expr }
    }

    fn __str__(&self, py: Python) -> PyResult<String> {
        let ident_str = self.ident.borrow(py).__str__();
        let expr_str = self.expr.borrow(py).__str__(py)?;
        Ok(format!("{}: {}", ident_str, expr_str))
    }

    fn __repr__(&self) -> String {
        "Rule(ident: ..., expr: ...)".to_string()
    }
}

/// Convert Rust AST to Python-compatible objects
pub fn convert_expr_to_py(expr: &ast::Expr, py: Python) -> PyResult<PyObject> {
    match expr {
        ast::Expr::Number(n) => {
            let unit = if let Some(u) = &n.unit {
                Some(convert_unit_to_py(u, py)?)
            } else {
                None
            };
            let py_number = PyNumber::new(n.value, unit);
            Ok(Py::new(py, py_number)?.into_py(py))
        }
        ast::Expr::Boolean(b) => {
            let py_bool = PyBoolean::new(b.value);
            Ok(Py::new(py, py_bool)?.into_py(py))
        }
        ast::Expr::Identifier(id) => {
            let py_ident = PyIdentifier::new(id.name.clone());
            Ok(Py::new(py, py_ident)?.into_py(py))
        }
        ast::Expr::Binary { left, op, right } => {
            let a = convert_expr_to_py(left, py)?;
            
            // Map operator names
            let op_str = match op {
                ast::BinaryOp::Add => "+",
                ast::BinaryOp::Subtract => "-",
                ast::BinaryOp::Multiply => "*",
                ast::BinaryOp::Divide => "/",
                ast::BinaryOp::Power => "^",
                ast::BinaryOp::Modulo => "%",
                ast::BinaryOp::LessThan => "<",
                ast::BinaryOp::GreaterThan => ">",
                ast::BinaryOp::LessEqual => "<=",
                ast::BinaryOp::GreaterEqual => ">=",
                ast::BinaryOp::Equal => "==",
                ast::BinaryOp::NotEqual => "!=",
                ast::BinaryOp::And => "and",
                ast::BinaryOp::Or => "or",
            }.to_string();
            
            let b = convert_expr_to_py(right, py)?;
            let py_expr = PyExpression::new(a, Some(op_str), Some(b));
            Ok(Py::new(py, py_expr)?.into_py(py))
        }
        ast::Expr::Unary { op, operand } => {
            let py_operand = convert_expr_to_py(operand, py)?;
            let op_str = match op {
                ast::UnaryOp::Not => "not",
                ast::UnaryOp::Negate => "-",
                ast::UnaryOp::Plus => "+",
                ast::UnaryOp::BitwiseNot => "~",
            }.to_string();
            let py_unary = PyUnaryExpression::new(op_str, py_operand);
            Ok(Py::new(py, py_unary)?.into_py(py))
        }
        ast::Expr::FunctionCall(call) => {
            let py_args = PyList::empty_bound(py);
            for arg in &call.args {
                let py_arg = convert_expr_to_py(arg, py)?;
                py_args.append(py_arg)?;
            }
            let py_func = PyFunctionCall::new(call.name.clone(), py_args.unbind());
            Ok(Py::new(py, py_func)?.into_py(py))
        }
        ast::Expr::Ternary { condition, true_expr, false_expr } => {
            // Convert ternary to Expression: condition ? true_expr : false_expr
            // Python doesn't have this exact form, so we convert it to a FunctionCall
            // or could create a special TernaryExpression class
            let cond = convert_expr_to_py(condition, py)?;
            let true_val = convert_expr_to_py(true_expr, py)?;
            let false_val = convert_expr_to_py(false_expr, py)?;
            
            // Create a FunctionCall to represent ternary: ternary(cond, true_val, false_val)
            let py_args = PyList::empty_bound(py);
            py_args.append(cond)?;
            py_args.append(true_val)?;
            py_args.append(false_val)?;
            let py_func = PyFunctionCall::new("ternary".to_string(), py_args.unbind());
            Ok(Py::new(py, py_func)?.into_py(py))
        }
    }
}

fn convert_unit_to_py(unit: &ast::Unit, py: Python) -> PyResult<Py<PyUnit>> {
    match unit {
        ast::Unit::Si(si_unit) => {
            let prefix_str = si_unit.prefix.as_ref().map(|p| p.to_string());
            let unit_str = si_unit.unit.to_string();
            let py_si = PySiUnit::new(unit_str, prefix_str);
            let py_si_obj = Py::new(py, py_si)?;
            let py_unit = PyUnit::new(py_si_obj.into_py(py));
            Py::new(py, py_unit)
        }
        ast::Unit::Time(time_unit) => {
            let py_time = PyTimeUnit::new(time_unit.to_string());
            let py_time_obj = Py::new(py, py_time)?;
            let py_unit = PyUnit::new(py_time_obj.into_py(py));
            Py::new(py, py_unit)
        }
    }
}

pub fn convert_rule_to_py(rule: &ast::Rule, py: Python) -> PyResult<Py<PyRule>> {
    let py_ident = PyIdentifier::new(rule.identifier.name.clone());
    let py_ident_obj = Py::new(py, py_ident)?;
    
    let expr_obj = convert_expr_to_py(&rule.expression, py)?;
    let py_expr = if let Ok(expr) = expr_obj.extract::<Py<PyExpression>>(py) {
        expr
    } else {
        // Wrap in Expression if not already
        let py_expr_obj = PyExpression::new(expr_obj, None, None);
        Py::new(py, py_expr_obj)?
    };
    
    let py_rule = PyRule::new(py_ident_obj, py_expr);
    Py::new(py, py_rule)
}

/// Callable[..., float | bool]
pub type PyRuleFunction = Box<dyn Fn(&[PyObject]) -> PyResult<PyObject> + Send + Sync>;



#[pyclass(name = "PackedRuleFunction")]
pub struct PackedRuleFunction{
    #[pyo3(get, set)]
    pub identifier: Py<String>,
    #[pyo3(get, set)]
    pub function: Py<PyRuleFunction>,
    #[pyo3(get, set)]
    pub parameters: Vec<String>,
}

#[pymethods]
impl PackedRuleFunction{
    #[new]
    fn new(identifier: Py<String>, function: Py<PyRuleFunction>, parameters: Vec<String>) -> Self {
        PackedRuleFunction { identifier, function, parameters }
    }


    fn __repr__(&self) -> String {
        format!("PackedRuleFunction(identifier: '{}', parameters: {:?})", self.identifier.borrow().as_str(), self.parameters)
    }

    fn  __call__(&self, py: Python, args: &PyList) -> PyResult<PyObject> {
        let func = self.function.bind(py);
        let mut rust_args = Vec::new();
        for arg in args.iter() {
            rust_args.push(arg.into_py(py));
        }
        func(&rust_args)
    }
}